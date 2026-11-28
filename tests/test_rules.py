from pathlib import Path

import pytest

from missionrules.engine import parse_rules
from missionrules.simulator import simulate

RULES = parse_rules((Path(__file__).parent.parent / "examples" / "safety.yaml").read_text(encoding="utf-8"))


def events(**options):
    return [(t, s, e) for t, s, e in simulate(RULES, **options)]


def test_geofence_brings_drone_home():
    log = events(drain=0.1)
    assert any("Geofence" in x for _, _, e in log for x in e)
    final = log[-1][1]
    assert (final["distance"], final["altitude"]) == (0, 0)
    assert max(s["distance"] for _, s, _ in log) <= 510


def test_link_loss_triggers_return():
    log = events(link_loss_at=5)
    assert log[4][1]["mode"] == "return_home"


def test_critical_battery_lands_even_away_from_home():
    final = events(battery=20, drain=1)[-1][1]
    assert final["mode"] == "land"


def test_each_rule_fires_once():
    names = [x for _, _, e in events() for x in e]
    assert len(names) == len(set(names))


@pytest.mark.parametrize("text", [
    "", "rules: []", "rules: [{name: x}]",
    "rules: [{name: x, when: {field: speed, op: '<', value: 1}, then: land}]",
    "rules: [{name: x, when: {field: battery, op: '!!', value: 1}, then: land}]",
    "rules: [{name: x, when: {field: battery, op: '<', value: low}, then: land}]",
    "rules: [{name: x, when: {field: battery, op: '<', value: 1}, then: explode}]",
])
def test_bad_rules_are_rejected(text):
    with pytest.raises(ValueError):
        parse_rules(text)
