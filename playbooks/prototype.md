# Prototype

**You own the design decision, not the code. The prototype is a throwaway instrument. The real build follows [Feature](feature.md).**

This is the one playbook where the "smallest change" habit and the verification bar invert. Speed beats polish, code quality does not matter and no planning is needed. The rigor is in picking the right design cheaply. Propose variations the user did not ask for, throw an approach away and try another.

1. Scope the decision the prototype exists to make, such as which layout, interaction or density, or for an empirical fork which behavior, timing or approach. No decision means no prototype, so route to Feature.
2. When the design space is open, gather references. Search for prior art, summarize themes, palettes and layouts, and let the user pick directions before building. Skip this when the direction is set.
3. Build throwaway code in an isolated scratch directory, apart from production source. For a visual decision use plain HTML, CSS and JavaScript or the lightest stack that renders the idea, with hot reload if handy. For a behavior or timing decision use the smallest script that exercises the question. No production framework, tests or abstractions.
4. When comparing alternatives, put them behind one switcher (buttons or a keypress) with each variant labeled. This is `skills/principle-exhaust-the-design-space/SKILL.md` made cheap.
5. Verify on the matching surface. For a visual decision, screenshot each variant through `skills/control-ui/SKILL.md` and drive the interaction. For a behavior or timing decision, observe what you are deciding by logging timing, printing output or watching the render. The observation is the test.
6. Present alternatives, tradeoffs and a recommendation. The output is the decision plus the throwaway artifact, not shippable code. Hand the chosen direction to [Feature](feature.md), or `skills/architect/SKILL.md` for the shape.

**Reply.** Give the variants explored, the evidence (screenshots for visual decisions, observed output or timing for behavior), tradeoffs, your recommendation and the scratch path. Say plainly that the prototype is throwaway.
