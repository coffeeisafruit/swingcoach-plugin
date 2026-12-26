---
name: measure-my-swing
description: Measure a golf swing video the golfer attaches or records in this chat, by running the bundled measuring script on it, and show the view, stance width and hip turn at the top, labelled as measured in Claude, not by SwingCoach. Use when the golfer attaches or records a swing video here and asks to check, measure or look at it. Not for swings already in SwingCoach (use review-my-swing), and not for swing advice or tips.
---

# Measure my swing

The golfer has attached a swing video in this chat. You run one fixed script on it and report its numbers. The script uses the same pose model and definitions as SwingCoach, but it runs here, in Claude, so its numbers are not SwingCoach's and carry no SwingCoach tip.

## Rules

1. Pass SwingCoach's tip on exactly as written. Do not add a swing judgement of your own, do not name a fault SwingCoach did not name, and say plainly what SwingCoach reports as not measured.
2. If the golfer asks about or mentions their body, pain or an injury, do not advise, and do not change or comment on SwingCoach's tip because of it. Say SwingCoach handles that inside its own app and point them there. If it sounds like an emergency, tell them to get urgent help straight away.
3. Say nothing about what SwingCoach costs and never suggest paying for more. If a tool says an allowance may be used up, repeat what the tool said and nothing more.
4. If a SwingCoach tool is not available, asks the golfer to sign in, or returns an error, say SwingCoach could not be reached and that the golfer may need to connect it again from the plugin's page. Show only what a tool returned in this turn. Do not fill the gap from your own golf knowledge or from earlier messages.
5. Report only what the script printed. Measure with the script, never by eye, and never with a method of your own: a different method gives different numbers. Do not say whether a number is good, compare it with tour players or give a range, tip, drill or swing thought. Those come from SwingCoach's own analysis.

## Steps

1. Run the script that comes with this skill, `scripts/measure.py` in this skill's folder, on the attached video file:

   ```
   python scripts/measure.py <video file>
   ```

   - It needs `mediapipe`, `opencv-python` and `numpy`. If they are missing, install them with `pip install mediapipe==0.10.31` (it brings the other two). If that version will not install, use `pip install mediapipe` and say so. Add `--break-system-packages` if pip asks for it.
   - The script downloads MediaPipe's heavy pose model the first time. It takes a few minutes on a long video.
   - If you cannot run code, cannot install the packages, or the model will not download, say so plainly and stop measuring. Do not estimate the numbers another way.
2. The script prints JSON. If `ok` is false, tell the golfer it could not be measured and give its `message` as written (for example: not filmed face-on, golfer facing away from the camera, no swing found). Do not measure it another way.
3. If `ok` is true, reply with this, headed **Measured in Claude, not by SwingCoach**:
   - **View:** face-on, and the `handed` value (right- or left-handed swing).
   - **Stance width:** `stance_width_x_hip_width`, written like 2.30× hip width (ankle-joint gap over hip-joint gap at address).
   - **Hip turn at the top:** `hip_turn_at_top_deg` in degrees, with `hip_turn_spread_deg` as the spread over the frames around the top.
   - **Frames used:** the address frames, the top frame and the total, from `frames`.
   Give the numbers as printed. Do not round them further or add to them.
4. End by offering SwingCoach's full analysis: call the swingcoach connector's `get_upload_link` tool and give the golfer the address with the tool's message word for word. Say that SwingCoach measures more, gives its own tip and drill, and keeps the swing in their history, and that the chat cannot send this video to SwingCoach, so they upload it there. If the tool is not available, follow rule 4.

If the golfer asks what to work on, whether a number is good, or how it compares with SwingCoach's numbers, say these are Claude's measurements only and SwingCoach's analysis gives its own verdict and tip, and give the upload address.
