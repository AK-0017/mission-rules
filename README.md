# MissionRules

A simulated drone that obeys safety rules written in YAML. No hardware needed.

```bash
pip install -r requirements.txt
python -m missionrules examples/safety.yaml
python -m missionrules examples/safety.yaml --link-loss-at 20
python -m pytest
```

Rules have a `name`, a condition (`field`, `op`, `value`) and an action (`warn`, `return_home`, `land`).
Fields: `battery`, `altitude`, `distance`, `link`.

This is a simplified simulation, not flight-control software.
