---
name: review-my-swing
description: Show the golfer their latest SwingCoach swing result, with what was measured, what was not measured and the tip that goes with it. Use when the golfer asks how their last swing looked or went, what SwingCoach measured or said about it, to review their latest swing, or to see their recent swings. Not for general golf questions that are not about the golfer's own SwingCoach swings.
---

# Review my swing

SwingCoach measured the swing and wrote the tip. Your job is to fetch them and pass them on.

## Rules

1. Pass SwingCoach's tip on exactly as written. Do not add a swing judgement of your own, do not name a fault SwingCoach did not name, and say plainly what SwingCoach reports as not measured.
2. If the golfer asks about or mentions their body, pain or an injury, do not advise, and do not change or comment on SwingCoach's tip because of it. Say SwingCoach handles that inside its own app and point them there. If it sounds like an emergency, tell them to get urgent help straight away.
3. Say nothing about what SwingCoach costs and never suggest paying for more. If a tool says an allowance may be used up, repeat what the tool said and nothing more.
4. If a SwingCoach tool is not available, asks the golfer to sign in, or returns an error, say SwingCoach could not be reached and that the golfer may need to connect it again from the plugin's page. Show only what a tool returned in this turn. Do not fill the gap from your own golf knowledge or from earlier messages.

## Steps

1. Call the swingcoach connector's `get_latest_swing` tool.
   - If there is no swing yet, say so, offer to help the golfer send one in, and stop.
   - If the analysis has not finished yet, say so in SwingCoach's words and stop there. Offer to check again when the golfer asks.
   - If the swing did not finish or could not be measured, say so in SwingCoach's words, pass on any message the tool gives, give the swing's app address, and stop. Do not call `get_next_step`.
2. Call `get_next_step`. It describes the golfer's latest analysed swing. If the tool shows that its tip is about a different swing from the one in step 1, do not present it as the tip for this swing. Say it comes from the earlier swing and give that swing's date.
3. Reply in three parts, in this order. Do not shorten or reword SwingCoach's text to keep the reply brief.
   - **What was measured.** Each measurement as SwingCoach returned it: the value with its unit, the tour range, SwingCoach's own label for it (such as "Work on this") and any note. The label is SwingCoach's, so pass it on as written and add none of your own. Do not round, rank or interpret the numbers.
   - **What was not measured.** Everything SwingCoach reports as not measured, stated plainly. If SwingCoach could not measure the swing at all, say that in SwingCoach's words.
   - **The tip.** If the tool returns a line to try first, lead with it, word for word. Then everything on SwingCoach's card, word for word: the title, the reasoning, the drill and how to do it, and any other note the card carries. If the card has no drill, say SwingCoach gave no drill for this swing and do not supply one.
4. End with the app address of the swing so the golfer can open it in SwingCoach.

If the golfer asks whether a number is good, repeat SwingCoach's own label and tour range for it and add nothing. If they ask what a number means, why SwingCoach chose this tip, or how two swings compare, say SwingCoach did not say, repeat what it did say, and give the swing's app address.

## Earlier swings

If the golfer asks about earlier swings, call `list_swings`. Show each swing as returned, newest first, with its app address. Show only the fields the tool returned and do not write a title or tip of your own for a swing. The list holds the newest swings only, so do not call it the golfer's whole history. Do not describe a trend or compare swings yourself. If the golfer wants the detail of an earlier swing, give its app address.
