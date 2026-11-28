# How it works

1. `engine.py` validates the YAML into `Rule` objects. Operators come from a fixed table, so a rule file can never run code.
2. `simulator.py` updates the drone once per second and checks each rule.
3. A rule fires once. Actions have ranks, so `land` overrides `return_home` and never the other way round.

## Try changing
- Support two conditions in one rule.
- Add wind that raises battery drain.
- Estimate the battery needed to get home instead of using a fixed threshold.
