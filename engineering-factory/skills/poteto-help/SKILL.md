---
name: poteto-help
description: "Guide the user through this engineering toolkit: setup, how to start a task, and which skill, playbook, or principle fits. Use when the user asks how to use pstack or which skill to pick."
---

# Poteto help

Answer the question, give a prompt the user can send, and name the file the answer came from. For a help question, don't start the work: a full run costs time and tokens, so let them send the prompt.

A message that asks for work is not a help question. Follow [START.md](../../START.md) if present, otherwise the matching skill below, and do the work.

This file maps questions to skills. Read the skill you route to before quoting it, and trust it over this map.

## Find out what they need

Infer it from the message. If unclear, ask one multiple-choice question: get set up, start a task, pick a skill, fix a run that went wrong, or customize the toolkit.

Mention these only when they matter: the project has no `verify-*` skill or app harness ([create-verification-skill](../create-verification-skill/SKILL.md)); a race or invariant that tests rarely reach has no formal check ([create-formal-verification-skill](../create-formal-verification-skill/SKILL.md)).

## Get set up

Nothing needs installing. Point your agent at [START.md](../../START.md), or at any one `SKILL.md`, and give it a goal and a check that can pass or fail. Optionally record who fills each role with [setup-pstack](../setup-pstack/SKILL.md). For wording the first prompt, see [references/prompting.md](references/prompting.md).

To spend less: pick a small budget, run work sequentially, use shorter panels, and save the full process for work that needs rigor.

## Pick a skill

| The user wants to | Skill |
|---|---|
| Check the agent understood the goal | [in-your-own-words](../in-your-own-words/SKILL.md) |
| Rewrite a prompt deeper, not bigger | [sharpen](../sharpen/SKILL.md) |
| Learn the expert words for what they're building | [reframe](../reframe/SKILL.md) |
| Know how code works, or where new code goes | [how](../how/SKILL.md) |
| Know why code is this way | [why](../why/SKILL.md) |
| Understand a change or subsystem | [teach](../teach/SKILL.md) |
| Rebuild context on their recent work | [recall](../recall/SKILL.md) |
| Catch up on this chat, with pending decisions | [ketchup](../ketchup/SKILL.md) |
| The same, as a short video | [ketchup-video](../ketchup-video/SKILL.md) |
| Find what a diff could break elsewhere | [blast-radius](../blast-radius/SKILL.md) |
| Settle types and module shape first | [architect](../architect/SKILL.md) |
| Get several attempts and merge the best | [arena](../arena/SKILL.md) |
| Split checks into slices or race workers | [swarm](../swarm/SKILL.md) |
| Have reviewers try to break a change | [interrogate](../interrogate/SKILL.md) |
| Audit a branch for bugs and security | [thermo-nuclear-review](../thermo-nuclear-review/SKILL.md) |
| Harsh maintainability review | [thermo-nuclear-code-quality-review](../thermo-nuclear-code-quality-review/SKILL.md) |
| Both reviews together | [thermos](../thermos/SKILL.md) |
| Fix a bug test-first | [tdd](../tdd/SKILL.md) |
| Apply TypeScript rules | [typescript-best-practices](../typescript-best-practices/SKILL.md) |
| Strip comments before review | [no-comments](../no-comments/SKILL.md) |
| Remove AI code slop | [deslop](../deslop/SKILL.md) |
| Clean AI tells out of prose | [unslop](../unslop/SKILL.md) |
| Write docs, RFCs, PR text, commit messages | [technical-writing](../technical-writing/SKILL.md) |
| Hear the last reply in plain words | [bro](../bro/SKILL.md) |
| Drive or inspect a UI | [control-ui](../control-ui/SKILL.md) |
| Create or maintain an app verification skill | [create](../create-verification-skill/SKILL.md), [maintain](../maintain-verification-skill/SKILL.md) |
| Create or maintain formal verification | [create](../create-formal-verification-skill/SKILL.md), [maintain](../maintain-formal-verification-skill/SKILL.md) |
| Chart a TLA+ model or Lean 4 proof | [statechart](../statechart/SKILL.md) |
| Vet a performance number | [benchmark-checklist](../benchmark-checklist/SKILL.md) |
| Run a large or unattended change | [figure-it-out](../figure-it-out/SKILL.md) |
| Keep a decision log | [show-me-your-work](../show-me-your-work/SKILL.md) |
| Fix failing CI or merge conflicts | [fix-ci](../fix-ci/SKILL.md), [fix-merge-conflicts](../fix-merge-conflicts/SKILL.md) |
| Summarize PR comments | [get-pr-comments](../get-pr-comments/SKILL.md) |
| Make a PR easy to review | [make-pr-easy-to-review](../make-pr-easy-to-review/SKILL.md) |
| Summarize what they got done | [what-did-i-get-done](../what-did-i-get-done/SKILL.md) |
| Capture their working style | [automate-me](../automate-me/SKILL.md) |
| Turn a session's lessons into edits | [reflect](../reflect/SKILL.md) |
| Stop agents repeating mistakes | [correct](../correct/SKILL.md) |
| Prune agent-facing prose | [no-prose](../no-prose/SKILL.md) |

Close calls: how is what the code does, why is the reasons, teach explains both plainly. Arena gives everyone the same brief and merges; swarm splits or races and reports. Interrogate attacks the diff; blast-radius looks outside it. Recall spans chats; ketchup covers this one.

## Playbooks and principles

Playbooks are step lists in [playbooks/](../../playbooks/), if this toolkit includes them. Describe the task and [START.md](../../START.md) picks one. Principles are the sibling `principle-*` skills. Steer with their names, as in "apply prove it works. show me the real output."

## Fix a run that went wrong

| Symptom | Fix |
|---|---|
| The process stopped applying | Name START.md or the skill again in the new task. |
| A question was treated as the next task step | Say "new task" or "just answer". |
| A skill didn't load | Give the agent the path to its `SKILL.md`. |
| Parallel workers overwrote each other | One worktree or directory each. |
| An unattended run finished nothing | Give it a pass/fail check, not a duration. |
| Success claimed from a green build | Ask for the real command, flow, stored value, or profile. |

See [references/prompting.md](references/prompting.md) for one-line steers.

## Reply

Lead with the answer. Give at most one example prompt, adapted from [references/recipes.md](references/recipes.md), then the file path. Keep it short.
