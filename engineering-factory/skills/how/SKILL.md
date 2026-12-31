---
name: how
description: "Use for 'how does X work', code walkthroughs before changing something, and placement, ownership, or layering questions ('where should this live', 'is this the right layer'). Explains subsystem architecture, runtime flow, and mental models. Use why for motivation."
---

# How

Explore the codebase to answer "how does X work?" questions. Stay read-only.

If the scope is ambiguous, state your interpretation and explore. The user can redirect.

## 1. Explore and explain

Do it yourself, or hand the whole job to one helper so the exploration stays out of your main context. Either way, work to this brief:

> Write an architectural explanation for a senior engineer who is unfamiliar with this area. After reading it they should understand the architecture well enough to start working in it confidently.

Method: find the entry points (routes, commands, handlers, exports). Follow one real request or event end to end, reading each file on the path. Note where state lives, who writes it, and where the boundaries are. Check your claims against callers and tests. Cite `file:line`. Mark anything you inferred and did not read.

## 2. Present

Lead with the mental model, then the flow, then the details that bite. For a placement question, name the owning layer and why. If a helper wrote it, edit lightly and do not substantially rewrite.
