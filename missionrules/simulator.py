from .engine import ACTIONS, Rule

SPEED = 8.0          # metres per second, horizontal
CLIMB = 3.0          # metres per second, vertical
CRUISE = 40.0        # metres


def simulate(rules: list[Rule], battery: float = 100.0, drain: float = 0.5,
             link_loss_at: int | None = None, max_seconds: int = 600):
    """Fly outwards, apply rules once per second, and yield (time, state, events)."""
    state = {"battery": battery, "altitude": 0.0, "distance": 0.0, "link": 1}
    mode = "mission"
    fired: set[Rule] = set()
    for second in range(1, max_seconds + 1):
        if link_loss_at is not None and second >= link_loss_at:
            state["link"] = 0
        events = []
        for rule in rules:
            if rule not in fired and rule.matches(state):
                fired.add(rule)
                events.append(f"{rule.name} -> {rule.action}")
                if ACTIONS[rule.action] > ACTIONS.get(mode, 0):
                    mode = rule.action

        if mode == "land":
            state["altitude"] = max(0.0, state["altitude"] - CLIMB)
        else:
            state["altitude"] = min(CRUISE, state["altitude"] + CLIMB)
            if mode == "mission":
                state["distance"] += SPEED
            else:
                state["distance"] = max(0.0, state["distance"] - SPEED)
                if state["distance"] == 0:
                    mode = "land"
                    events.append("reached home -> land")
        state["battery"] = max(0.0, state["battery"] - drain)

        yield second, {**state, "mode": mode}, events

        if state["battery"] == 0:
            return
        if mode == "land" and state["altitude"] == 0:
            return
