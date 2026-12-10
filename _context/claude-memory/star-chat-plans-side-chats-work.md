---
name: star-chat-plans-side-chats-work
description: "In the starred live chat, do plan and conversation only; start side agent chats for every task, with model and effort matched to complexity"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 47d57bb7-28a6-4d71-a0e6-4f5d2f5b5184
  modified: 2026-11-23T02:51:57.633Z
---

The starred live chat ("★ ... talk to me here") is for the plan and the conversation only. Side agent chats do the tasks. Choose their model and effort from the complexity of the task.

The user's words (2026-11-23, Wattleview Grove star chat, from the mobile): "just remindong you of how the migration pack works, this main starred chat is only supposed to be for planning and conversation while you start side agent chats who will handle the tasks based on their complexity."

A few minutes later the user added: "Do not burn fable credits when not necessary". The star chat runs on Fable; side chats run on Sonnet (mechanical) or Opus (judgement), not Fable.

**Why:** The star chat had done hours of Unreal editor work itself (character drafts, captures, scripts). It auto-compacted more than twenty times. The user had to remind me. (My interpretation: the star chat must stay small and available for the user; long tool work fills it.)

**How to apply:** At the start of a star chat turn that has real work in it, write the brief and start a side chat (`start_session`, `user_asked`, fresh, same folder, model and effort named) instead of the first tool call of the work. The star chat keeps: the conversation, the plan, the design decisions, a look at every result before the user sees it, and `BRIEF.md`. Quick things (one read, one small edit, a few tool calls) can stay. The global `CLAUDE.md` also says to prefer subagents for reads and checks; a task with many tool calls is a side chat.
