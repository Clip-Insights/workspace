# Authoring or modifying a skill

**You own the skill's voice.**

1. Use the host's skill-authoring guidance if it has any. Otherwise follow the Agent Skills format, a folder holding a `SKILL.md`.
2. Validate the skill. Frontmatter has `name` and `description`, every referenced file exists, and cross-skill links resolve.
3. Write test cases if the skill is structural. Skip them if it is subjective.
4. In this factory run `uv run --locked tools/validate.py --catalog` and `./scripts/verify`.
5. For a requested PR use [Opening a PR](opening-a-pr.md).

When in doubt, delete. Keep only prose that changes a decision. Tell the reader to do the thing and skip the reason. Explain only when the rule is confusing without one. Match tone to scope. Point at structural sources (types, READMEs, config) per `skills/principle-encode-lessons-in-structure/SKILL.md`. Delegate to other skills by path and do not restate them. If you keep hitting a workflow that no skill captures, propose a new skill.

**Reply.** Give a summary of the skill, the key design decisions and the validation notes.
