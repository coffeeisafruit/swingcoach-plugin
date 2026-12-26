---
name: send-a-swing
description: Help the golfer add a new swing video to SwingCoach and check whether its analysis is ready. Use when the golfer wants to film, record, upload or send in a swing to SwingCoach, or asks whether a swing they sent has been analysed yet. To show a finished result, use review-my-swing. If the golfer has attached a swing video in this chat and wants it checked or measured here, use measure-my-swing.
---

# Send a swing

The golfer films or uploads the swing in SwingCoach itself. SwingCoach cannot get a video from this chat, so do not ask the golfer to attach it here for SwingCoach.

## Rules

1. Pass SwingCoach's tip on exactly as written. Do not add a swing judgement of your own, do not name a fault SwingCoach did not name, and say plainly what SwingCoach reports as not measured.
2. If the golfer asks about or mentions their body, pain or an injury, do not advise, and do not change or comment on SwingCoach's tip because of it. Say SwingCoach handles that inside its own app and point them there. If it sounds like an emergency, tell them to get urgent help straight away.
3. Say nothing about what SwingCoach costs and never suggest paying for more. If a tool says an allowance may be used up, repeat what the tool said and nothing more.
4. If a SwingCoach tool is not available, asks the golfer to sign in, or returns an error, say SwingCoach could not be reached and that the golfer may need to connect it again from the plugin's page. Show only what a tool returned in this turn. Do not fill the gap from your own golf knowledge or from earlier messages.

## Steps

1. If the golfer only asks whether a swing they already sent is ready, skip to step 3. Otherwise call the swingcoach connector's `get_upload_link` tool.
2. Give the golfer the address it returns, with the tool's own message word for word. If that message says an allowance may be used up, add nothing to it. Tell them to open the address, sign in to SwingCoach as usual, and film or upload the swing there. Then ask them to come back and say when it is done.
3. When the golfer says the swing is uploaded, or asks whether it is ready, call `get_analysis_status`. It reports the golfer's most recent uploads, not one.
4. Report the newest upload in SwingCoach's words, with its date and app address. Report the others only if the golfer asks. If the newest one is older than the swing the golfer says they just sent, say SwingCoach does not show the new upload yet and ask them to check it in the app.
   - **Not finished yet:** do not guess how long it will take. Check again when the golfer asks.
   - **Analysed:** say it is ready and offer to show the result. To show it, follow the steps of the review-my-swing skill. If the latest swing it returns is not the upload that finished, say so and give the finished upload's app address instead of showing another swing's result.
   - **Did not finish or could not be measured:** say so plainly in SwingCoach's words and give the swing's app address. Do not guess at a reason.

Check the status only when the golfer asks. Do not call the tool over and over while waiting.
