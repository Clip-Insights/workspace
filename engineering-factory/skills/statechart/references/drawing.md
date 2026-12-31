# Drawing a TLA+ state chart

Use `stateDiagram-v2`. Draw from TLC's dumped graph and traces, not from the spec text.

## State labels

Label states with what the user sees or cares about ("Paying", "Lease held, write pending"), without variable names. Merge model states that behave alike. Use parent states for nested modes and `--` regions for independent parts.

## Arrow labels

Write what happens ("you press play", "the connect fails"), not action names. Add a condition in brackets when one is required: `you press play [while the file loads]`. Actions that produce the same chart transition share one arrow. When an unlabelled value decides the target, name the outcome.

## Size

Aim for 20 arrows or fewer. First coarsen labels and drop details the user does not need. If you hide steps:

- keep every chart state reachable from a start state
- keep at least one outgoing arrow from every state that can step in the model
- hide all the steps behind an arrow or none, so its condition is not narrowed
- list the hidden steps in the hand-off

Never merge a rule-breaking state into a clean one, or merge states that break different rules. Above about 500 model states, draw only the bug paths.

## Marks

- `breaks`: every model state behind the chart state breaks a rule
- `mayBreak`: only some do

```
classDef breaks fill:#ffecee,stroke:#e72e3b,stroke-width:2px
classDef mayBreak fill:#fff3e6,stroke:#e8730c,stroke-width:2px
```

State in a legend which state breaks which rule. TLC explores past broken states, so mark post-bug states too.

## Check the drawing

For a small graph, check every edge in `graph.dot` maps to a chart arrow or a listed hidden step, and every chart arrow maps to at least one edge. For a large one, write a script that does this. Walk each bug trace along the chart.
