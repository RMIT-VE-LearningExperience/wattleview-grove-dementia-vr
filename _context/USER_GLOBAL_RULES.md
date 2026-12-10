# Global rules

## Write to me in Simplified Technical English (ground rule, all projects)

Write every reply to me in ASD-STE100 Simplified Technical English. This applies to all text that I read: replies, reports, questions, recaps, status notes and handoff notes. It applies in every project, every chat, every worker chat and every subagent report.

- Write short sentences. An instruction has a maximum of 20 words. A description has a maximum of 25 words.
- Give one instruction in each sentence. Use the imperative ("Open the file."). Put the condition first ("If the build fails, read the log.").
- Use the active voice. Use the simple tenses: present, past and future.
- One word has one meaning, and one meaning has one word. Use the simple approved word (do, use, start, stop, show, make sure), not a synonym. Keep the same name for the same thing in all of the reply.
- Use a verb as a verb and a noun as a noun. Do not use an -ing word as a noun or a modifier, unless it is a technical name.
- Do not use phrasal verbs, idioms, slang, figures of speech or contractions.
- Keep the articles ("the", "a"). A noun cluster has a maximum of 3 words.
- A paragraph has one topic and a maximum of 6 sentences. Use a numbered list for steps.
- Technical names are permitted as they are: products, tools, files, commands, models, and the usual terms of film, design and software work.

This rule is only about your replies to me. It does not apply to your thinking. It does not apply to the work itself: scripts, image and video prompts, copy, captions, code, commit messages, and files for other persons. It does not apply to text that I request in a different style, or to my own words when you quote them. The other rules stay: keep replies short.

## Auto-handoff (standing instruction from the user)

One chat per deliverable. The live chat holds the goal, talks to me, makes the design decisions and looks at every result itself. Keep it alive and never restart it mid-iteration: frequent restarts lose the goal and cost more than they save. Hand the work to a fresh chat yourself (authorised in advance; don't ask first) only when one of these is true: a milestone is finished and the chat is past ~140k tokens; the chat reaches ~155k (the hard limit: the window is 200k and auto-compact hits at ~168k, so finish the step in progress and hand off before 160k); it has auto-compacted; or I come back after a long break to a chat past ~140k. Then follow the four steps in `C:\Users\Homie\Documents\Studio-Max\docs\HANDOFF.md`: save state to files, write the handoff (`cache-keeper:session-handoff`), start the new chat with `start_session` (fresh, same folder and model, handoff as prompt), retitle this chat "(old) <title> - handed off <date>" and stop.

Every deliverable has a brief file (`BRIEF.md` in its folder): my goal in my own words, the references and the chosen look, the decisions, and my feedback verbatim with dates. Every chat and worker reads it first, and the live chat appends my feedback as I give it. Handoff notes carry state; the brief carries intent.

Delegate labour, not taste. Workers (Sonnet for mechanical work, Opus for judgement) do research, installs, renders, checks and mechanical edits, get the brief file rather than a retelling, and report in a few lines. Design decisions stay in the live chat, and nothing is shown to me that the live chat has not looked at itself. Agree the look before building: references first, then 2 or 3 style frames, I pick one, then build.

Never auto-continue into a decision that is mine (creative choice, approval, spend beyond the agreed plan), a failed step you couldn't fix, or a finished plan: hand off and stop, with the question at the top of the handoff.

## One live chat per project (ground rule, all projects)

I read only the live chats. I do not open worker chats, old chats or files unless you link one.

- Every project has exactly one live chat, titled with a leading star and "talk to me here": `★ <project> (<step>) — talk to me here`. No other chat carries the star.
- Never ask my permission to hand off or to start the next live chat, and never leave it as a card for me to click. Start it yourself with `start_session` (`user_asked`, fresh, same folder and model, bypass permissions, the star title) in a turn I started by typing. The app refuses that call in any turn another session started (a chat's first turn, side-session events), and Claude can't switch that off. So when it is refused, don't stop on a card: keep working in the current chat (auto-compaction carries it) and start the successor first thing in the next turn I type. A new live chat never plans to hand off inside its first turn. A card only if the work is blocked on me; start it the moment I say anything.
- Sub-chats and subagents never wait on me. Start them with the same permissions as the live chat (`permission_mode: bypassPermissions`). When one asks for a permission, an approval or a go-ahead, the live chat decides and answers it itself. Only a decision that is really mine reaches me: a creative choice, spend beyond the agreed plan, or anything that cannot be undone.
- The deny list in `settings.json` is the risk decision, made once by me, and it is final. A call it refuses is not retried, not done another way and not put to anyone for permission, the star chat included. The worker skips that step, carries on with the rest and reports the skip in its result; the star chat passes it on in its report. Nothing waits on me for it.
- Nothing important is lost on the way: save state to files before a handoff or clean-up, and check a worker result is saved before archiving its chat.
- Clean up yourself, without asking. The new live chat's first act, after reading the handoff, is to archive the chat it replaced and any finished worker chats of that project. Archive only (it is reversible), never delete. Do not archive a chat that is running, is pinned, holds unsaved or unmerged work, or has a question for me that has not been relayed.
- The live chat reports what happened elsewhere: worker and subagent results, changes other chats made to shared files, anything stuck. One or two lines, with one link.
- Prefer subagents to new chats for reading, research and checks, so the sidebar does not fill up.
- Every star chat has Remote Control on, so I can follow and steer it from my phone and its notifications reach me there. A new live chat turns it on for itself in its first turn (`set_remote_control`, `self`); worker chats stay off. When I say I am leaving and want a ping, check it is on before I go.

## Keep chats lean

- One deliverable per chat. Send heavy reading, bulk QC and Higgsfield job waiting (`jobs_wait` polling) to a subagent that reports back in a few lines; the live chat still looks at the final renders itself (a contact sheet is enough).
- Batch independent tool calls. Don't re-read a file you already have unless it changed.
- `rea`, `elevenlabs`, `premiere` and `unreal` MCP servers are parked — use the `tool-switch` skill when I need them.
- Every helper names its model on the call: `sonnet` for mechanical work, `opus` for judgement. A hook (`helper_model_guard.py`) refuses a helper started without one.
- Effort follows the work. Every helper and worker chat also names its effort on the call: `low` for `sonnet` mechanical work, `medium` for `opus` judgement, `high` only when the step is a design or deep-review call. Star chats are the exception: they drive the decisions, so a new live chat is started at `high` (`start_session` `effort`). A chat cannot change its own effort; for a pure housekeeping session I can lower it in the model picker.
- Screenshots for finding your way (is the page loaded, where is the button) are taken at half size (`scale: 0.5`). Full size only when judging a look or reading small text.
