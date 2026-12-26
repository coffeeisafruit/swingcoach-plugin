"""Measure stance width and hip turn at the top from a face-on golf swing video.

usage: python measure.py <video> [--model pose_landmarker_heavy.task]

Needs mediapipe, opencv-python and numpy, plus MediaPipe's heavy pose model
(fetched next to this script if missing). Prints one JSON object to stdout.
Uses the same pose settings and definitions as SwingCoach, but it is not
SwingCoach: results are "measured in Claude".
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path

import cv2
import numpy as np

MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
             "pose_landmarker_heavy/float16/1/pose_landmarker_heavy.task")
MODEL_SHA256 = "64437af838a65d18e5ba7a0d39b465540069bc8aae8308de3e318aad31fcbc7b"
MAX_WIDTH = 1280
NOSE, L_SH, R_SH, L_WR, R_WR, L_HIP, R_HIP, L_ANK, R_ANK = 0, 11, 12, 15, 16, 23, 24, 27, 28

# Face-on, the hip and shoulder joints sit apart by about 0.4-0.9 torso lengths;
# down the line they overlap (about 0.03-0.25). SwingCoach's own cut.
FACE_ON_MIN_RATIO = 0.33
MIN_TRACKED_SHARE = 0.3   # of frames with a person found
STILL_WINDOW_S = 0.3      # length of the stillest window that is the address
TOP_SPREAD_FRAMES = 3     # spread reported over the top +/- this many frames


def fail(reason, message, **extra):
    return {"ok": False, "reason": reason, "message": message, **extra}


class ModelMismatch(Exception):
    pass


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def checked(path):
    if sha256(path) != MODEL_SHA256:
        raise ModelMismatch(f"{path} is not the expected pose model (SHA-256 differs); not loading it")
    return path


def load_model(path=None):
    """The given model file, else one next to this script, else one cached in
    a private per-user folder (downloaded there if missing; the skill folder
    may be read-only). Every file is checked against MODEL_SHA256 first."""
    if path:
        return checked(Path(path))
    name = "pose_landmarker_heavy.task"
    local = Path(__file__).with_name(name)
    if local.exists():
        return checked(local)
    cache = Path.home() / ".cache" / "swingcoach"
    cache.mkdir(mode=0o700, parents=True, exist_ok=True)
    p = cache / name
    if p.exists():
        return checked(p)
    fd, tmp = tempfile.mkstemp(dir=cache, suffix=".part")
    try:
        with os.fdopen(fd, "wb") as f, urllib.request.urlopen(MODEL_URL) as r:
            shutil.copyfileobj(r, f)
        checked(tmp)
        os.replace(tmp, p)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return p


def track(video, model):
    """Pixel landmarks per frame, shape (frames, 33, 3): x, y, visibility.
    NaN where no person was found. MediaPipe heavy, VIDEO mode, one pose."""
    import mediapipe as mp
    from mediapipe.tasks import python as mp_tasks
    from mediapipe.tasks.python import vision

    options = vision.PoseLandmarkerOptions(
        base_options=mp_tasks.BaseOptions(model_asset_path=str(model)),
        running_mode=vision.RunningMode.VIDEO, num_poses=1,
        min_pose_detection_confidence=0.5, min_pose_presence_confidence=0.5,
        min_tracking_confidence=0.5)
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise ValueError(f"cannot open video: {video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    out = []
    with vision.PoseLandmarker.create_from_options(options) as landmarker:
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            h, w = frame.shape[:2]
            if w > MAX_WIDTH:
                h, w = round(h * MAX_WIDTH / w), MAX_WIDTH
                frame = cv2.resize(frame, (w, h), interpolation=cv2.INTER_AREA)
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            res = landmarker.detect_for_video(image, int(i / fps * 1000))
            if res.pose_landmarks:
                out.append([(p.x * w, p.y * h, p.visibility) for p in res.pose_landmarks[0]])
            else:
                out.append([(np.nan, np.nan, 0.0)] * 33)
            i += 1
    cap.release()
    return fps, np.array(out, dtype=float).reshape(-1, 33, 3)


def median3(a):
    """Centred 3-frame median, edges kept (as SwingCoach smooths turn)."""
    out = a.copy()
    for i in range(1, len(a) - 1):
        out[i] = np.nanmedian(a[i - 1:i + 2])
    return out


def turn(width, ref):
    return np.degrees(np.arccos(np.clip(width / ref, 0.0, 1.0)))


def analyse(fps, pts):
    n = len(pts)
    x = pts[:, :, 0]
    found = ~np.isnan(x[:, [L_SH, R_SH, L_HIP, R_HIP]]).any(axis=1)
    if n == 0 or found.mean() < MIN_TRACKED_SHARE:
        return fail("no_person", "No golfer was found in enough of the video to measure it.",
                    frames=n, frames_with_person=int(found.sum()))

    sh_mid = (pts[:, L_SH, :2] + pts[:, R_SH, :2]) / 2
    hip_mid = (pts[:, L_HIP, :2] + pts[:, R_HIP, :2]) / 2
    torso = float(np.nanmedian(np.abs(sh_mid[:, 1] - hip_mid[:, 1])))   # vertical, as SwingCoach
    hip_w = np.abs(x[:, L_HIP] - x[:, R_HIP])
    sh_w = np.abs(x[:, L_SH] - x[:, R_SH])

    # Heights in torso lengths above the shoulder line (image y points down).
    grip = (pts[:, L_WR, :2] + pts[:, R_WR, :2]) / 2   # both wrists: the hands share the grip
    rise = np.nan_to_num((sh_mid[:, 1] - grip[:, 1]) / torso, nan=-9.0)
    hands_low = rise < -0.75   # hands near or below the hip line (one torso below the shoulders)

    # The swing: the hands rise above the shoulders. Top: the highest hands
    # before they first come back down to hip height (impact), so the finish,
    # also hands high, is never picked. Address: the stillest window of hands
    # and hips before the takeaway (the last hands-low frame before the top).
    win = max(3, round(STILL_WINDOW_S * fps))
    up = np.where(rise > 0)[0]
    top = a0 = None
    if len(up):
        down = np.where(hands_low[up[0]:])[0]
        impact = int(up[0]) + int(down[0]) if len(down) else n
        top = int(np.argmax(rise[:impact]))
        low = np.where(hands_low[:top])[0]
        if len(low) and low[-1] + 1 >= win:
            motion = np.linalg.norm(np.diff(np.concatenate([grip, hip_mid], axis=1), axis=0), axis=1) / torso
            scores = [np.nanmean(motion[s:s + win - 1]) for s in range(int(low[-1]) + 2 - win)]
            a0 = int(np.nanargmin(scores))
    setup = slice(a0, a0 + win) if a0 is not None else slice(None)

    # View, judged at the set-up (a face-on finish turns the hips edge-on), or
    # over the whole clip when there is no set-up: the narrower of the
    # hip-joint and shoulder gaps against torso length.
    setup_torso = np.nanmedian(np.abs(sh_mid[setup, 1] - hip_mid[setup, 1]))
    view_ratio = float(min(np.nanmedian(hip_w[setup]), np.nanmedian(sh_w[setup])) / setup_torso)
    if view_ratio < FACE_ON_MIN_RATIO:
        return fail("not_face_on", "The video does not look face-on (it may be filmed down the line, "
                    "from the side). These measurements need a face-on video, filmed from in front "
                    "of the golfer.", view_ratio=round(view_ratio, 2), frames=n)

    # Facing the camera, the golfer's left joints sit on the image's right.
    left_on_right = np.nanmedian((x[setup, L_HIP] - x[setup, R_HIP]) + (x[setup, L_SH] - x[setup, R_SH]))
    if left_on_right < 0:
        return fail("facing_away", "The golfer has their back to the camera. These measurements "
                    "need a face-on video, filmed from in front of the golfer.", frames=n)

    if top is None:
        return fail("no_swing", "No swing was found: the hands never rise above the shoulders.", frames=n)
    if a0 is None:
        return fail("no_address", "The set-up before the swing is not in the video, or too short "
                    "to measure.", frames=n)
    a1 = a0 + win
    hip_ref = float(np.nanmedian(hip_w[a0:a1]))

    # Handedness: the hands travel to the trail side on the way back.
    travel = grip[top, 0] - np.nanmedian(grip[a0:a1, 0])
    trail_is_right = (np.nanmedian(x[a0:a1, R_SH]) - np.nanmedian(x[a0:a1, L_SH])) * travel > 0
    handed = "right" if trail_is_right else "left"

    stance = float(np.nanmedian(np.abs(x[a0:a1, L_ANK] - x[a0:a1, R_ANK]))) / hip_ref
    hip_turn = median3(turn(hip_w, hip_ref))   # at the top = median of the 3 frames around it
    lo, hi = max(0, top - TOP_SPREAD_FRAMES), min(n, top + TOP_SPREAD_FRAMES + 1)
    at_top = float(hip_turn[top])
    near = hip_turn[lo:hi]

    return {
        "ok": True,
        "measured_by": "measured in Claude, not by SwingCoach",
        "view": "face-on",
        "handed": handed,
        "stance_width_x_hip_width": round(stance, 2),
        "hip_turn_at_top_deg": round(at_top, 1),
        "hip_turn_spread_deg": [round(float(np.nanmin(near)), 1), round(float(np.nanmax(near)), 1)],
        "frames": {"total": n, "with_person": int(found.sum()), "fps": round(fps, 2),
                   "address": [a0, a1 - 1], "top": top, "top_spread": [lo, hi - 1]},
        "view_ratio": round(view_ratio, 2),
        "method": "MediaPipe Pose Landmarker heavy, VIDEO mode",
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("video")
    ap.add_argument("--model", help="path to pose_landmarker_heavy.task (fetched if not given)")
    args = ap.parse_args()
    try:
        import mediapipe
        model = load_model(args.model)
    except ModelMismatch as exc:
        print(json.dumps(fail("model_mismatch", str(exc))))
        return 1
    except Exception as exc:
        print(json.dumps(fail("no_model", f"Could not load MediaPipe or its pose model: {exc}")))
        return 1
    try:
        fps, pts = track(args.video, model)
    except Exception as exc:
        print(json.dumps(fail("cannot_read", f"Could not read the video: {exc}")))
        return 1
    try:
        result = analyse(fps, pts)
    except Exception as exc:
        result = fail("cannot_measure", f"Could not measure this video: {type(exc).__name__}: {exc}")
    result["mediapipe"] = mediapipe.__version__
    print(json.dumps(result, indent=1))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    sys.exit(main())
