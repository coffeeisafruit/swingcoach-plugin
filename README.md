# SwingCoach

Ask about your golf swing in a conversation with Claude. SwingCoach measures your swing video and writes your tip. Claude fetches both from your SwingCoach account and is told to pass them on as written.

SwingCoach does the measuring. The skills tell Claude not to add a swing opinion of its own, and to say so when SwingCoach could not measure something.

The one exception is `measure-my-swing`. If you attach a face-on swing video in the chat, Claude runs one fixed script on it in its own sandbox, with the same pose model and definitions as SwingCoach, and shows your stance width and hip turn at the top, labelled "measured in Claude, not by SwingCoach". It gives no tip or verdict. For SwingCoach's own analysis, upload the swing in SwingCoach.

## Skills

| Skill | What it does | Try asking |
|---|---|---|
| `review-my-swing` | Shows your latest swing: what was measured, what was not measured, and the tip | "Review my latest swing" |
| `what-to-practise` | Gives you the one next step to practise, with its drill, and your coach's latest note if you have a coach | "What should I practise today?" |
| `send-a-swing` | Gives you the address to film or upload a swing in SwingCoach, and checks whether the analysis is ready when you ask | "I want to send in a new swing" |
| `measure-my-swing` | Measures a face-on swing video you attach in the chat, in Claude: view, stance width and hip turn at the top. No tip. Needs Claude to be able to run code and install the pose model | "Measure this swing" (with a video attached) |

## Connect

The plugin comes with the SwingCoach connector. Add or connect it from the plugin's page, then sign in to your SwingCoach account. A consent page lists what Claude will be able to read before you agree.

You film or upload swings in SwingCoach itself. A video you attach in the chat stays with Claude: SwingCoach cannot get it from there.

## What the connection reads

The connection goes to SwingCoach at `swingcoach-test-xc545.ondigitalocean.app`. It reads only your own account, and only to read it:

- Your latest swing and its measurements
- Your next step and its drill
- Your swing history
- Notes from your coach that you can already see in SwingCoach
- The address of the SwingCoach upload screen, and whether your allowance for analyses may be used up
- Whether the analysis of your recent uploads is waiting, under way, done or did not finish

The connection only reads. It cannot change your swings, notes or settings. SwingCoach never sends Claude the answers you gave it about your body, or the flags, focus areas and routines it built from them. A note from your coach is passed on as your coach wrote it. Questions about your body belong in the SwingCoach app. Anything you type into the chat yourself goes to Claude, not to SwingCoach.

The plugin itself is text files and one measuring script, and stores nothing. The script downloads MediaPipe's pose model from Google the first time it runs. SwingCoach keeps a record that you connected Claude, so you can see the connection and end it. For each request, SwingCoach records which tool was called, for which account, when, and from which assistant, and keeps that record until the account is deleted. It does not store your conversation or the text of your requests. What SwingCoach returns becomes part of your conversation with Claude.

## Disconnect

Open your profile in SwingCoach, find "Connected assistants", and choose Disconnect. Access stops at once.

## Install

In Claude Code:

```
/plugin install swingcoach --marketplace coffeeisafruit/swingcoach-plugin
```

In Claude, add it from the plugin directory once it is listed.
