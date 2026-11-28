import math
import operator
from dataclasses import dataclass

import yaml

OPERATORS = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge, "==": operator.eq}
FIELDS = ("battery", "altitude", "distance", "link")
# A higher rank is more urgent. A drone never moves back to a less urgent mode.
ACTIONS = {"warn": 0, "return_home": 1, "land": 2}


@dataclass(frozen=True)
class Rule:
    name: str
    field: str
    op: str
    value: float
    action: str

    def matches(self, state: dict) -> bool:
        return OPERATORS[self.op](state[self.field], self.value)


def parse_rules(text: str) -> list[Rule]:
    """Read rules from YAML and reject anything unexpected. No code is ever evaluated."""
    data = yaml.safe_load(text)
    if not isinstance(data, dict) or not isinstance(data.get("rules"), list) or not data["rules"]:
        raise ValueError("file needs a non-empty 'rules' list")
    rules = []
    for number, item in enumerate(data["rules"], 1):
        try:
            when = item["when"]
            rule = Rule(str(item["name"]), when["field"], when["op"], when["value"], item["then"])
        except (KeyError, TypeError) as error:
            raise ValueError(f"rule {number} is missing {error}") from None
        if rule.field not in FIELDS:
            raise ValueError(f"rule {number}: unknown field {rule.field!r}")
        if rule.op not in OPERATORS:
            raise ValueError(f"rule {number}: unknown operator {rule.op!r}")
        if rule.action not in ACTIONS:
            raise ValueError(f"rule {number}: unknown action {rule.action!r}")
        if isinstance(rule.value, bool) or not isinstance(rule.value, (int, float)) or not math.isfinite(rule.value):
            raise ValueError(f"rule {number}: value must be a number")
        rules.append(rule)
    return rules
