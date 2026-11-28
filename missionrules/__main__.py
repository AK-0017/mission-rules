import argparse
import sys
from pathlib import Path

import yaml

from .engine import parse_rules
from .simulator import simulate


def main() -> int:
    parser = argparse.ArgumentParser(prog="missionrules", description="Simulate a drone obeying YAML rules.")
    parser.add_argument("rules", type=Path)
    parser.add_argument("--battery", type=float, default=100)
    parser.add_argument("--drain", type=float, default=0.5, help="battery percent used per second")
    parser.add_argument("--link-loss-at", type=int, help="second at which the radio link drops")
    args = parser.parse_args()
    try:
        rules = parse_rules(args.rules.read_text(encoding="utf-8"))
    except (OSError, ValueError, yaml.YAMLError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    for second, state, events in simulate(rules, args.battery, args.drain, args.link_loss_at):
        if events or second % 10 == 0:
            print(f"t={second:>3}s  {state['mode']:<11} battery={state['battery']:5.1f}%  "
                  f"alt={state['altitude']:4.0f}m  dist={state['distance']:5.0f}m  {'; '.join(events)}")
    print(f"Finished: battery {state['battery']:.1f}%, {state['distance']:.0f} m from home, altitude {state['altitude']:.0f} m")
    return 0


sys.exit(main())
