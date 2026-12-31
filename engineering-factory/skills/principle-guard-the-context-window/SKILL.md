---
name: principle-guard-the-context-window
description: "Apply when context is filling up: large outputs, long files, repeated reads, parallel work planning. Keep summaries in the main thread, not raw payloads."
---

# Guard the Context Window

**Why:** Context overflow degrades reasoning quality, creates compression artifacts, and halts progress.

**Pattern:**
- **Keep bulk out of the main thread.** Read large material in slices, or have a separate helper or session digest it. Carry forward summaries and pointers, not raw payloads.
- **Size phases and cap scope.** Limit files per phase, set turn budgets, account for mechanism costs.
