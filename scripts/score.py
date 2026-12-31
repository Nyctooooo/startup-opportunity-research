#!/usr/bin/env python3
"""Deterministic scorer for startup-opportunity-research (stdlib only)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

COMMERCIAL_WEIGHTS: dict[str, int] = {
    "problem": 20,
    "demand": 20,
    "access": 15,
    "validation_speed": 15,
    "revenue_margin": 10,
    "differentiation": 10,
    "durability": 10,
}

FOUNDER_KEYS: tuple[str, ...] = (
    "founder_skills",
    "founder_customer_access",
    "founder_time",
    "founder_capital",
    "founder_risk_tolerance",
)

CONFIDENCE_RANK: dict[str, int] = {
    "Low": 0,
    "Medium": 1,
    "High": 2,
}

FIT_RANK: dict[str, int] = {
    "Low": 0,
    "Medium": 1,
    "High": 2,
}

REQUIRED_KEYS: frozenset[str] = frozenset(
    list(COMMERCIAL_WEIGHTS.keys())
    + list(FOUNDER_KEYS)
    + ["confidence", "blocker", "web_access"]
)


def _is_strict_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate_input(data: Any) -> None:
    if not isinstance(data, dict):
        raise ValueError("Input JSON must be an object.")

    keys = set(data.keys())
    missing = sorted(REQUIRED_KEYS - keys)
    extra = sorted(keys - REQUIRED_KEYS)
    if missing:
        raise ValueError(f"Missing required keys: {', '.join(missing)}")
    if extra:
        raise ValueError(f"Unexpected keys: {', '.join(extra)}")

    for key in COMMERCIAL_WEIGHTS:
        val = data[key]
        if val is not None and (not _is_strict_int(val) or not (1 <= val <= 5)):
            raise ValueError(f"'{key}' must be an integer 1-5 or null, got {val!r}.")

    for key in FOUNDER_KEYS:
        val = data[key]
        if val is not None and (not _is_strict_int(val) or not (0 <= val <= 2)):
            raise ValueError(f"'{key}' must be an integer 0-2 or null, got {val!r}.")

    conf = data["confidence"]
    if not isinstance(conf, str) or conf not in CONFIDENCE_RANK:
        raise ValueError(f"'confidence' must be one of Low, Medium, High, got {conf!r}.")

    if not isinstance(data["blocker"], bool):
        raise ValueError(f"'blocker' must be a boolean, got {data['blocker']!r}.")
    if not isinstance(data["web_access"], bool):
        raise ValueError(f"'web_access' must be a boolean, got {data['web_access']!r}.")


def evaluate(data: dict[str, Any]) -> dict[str, Any]:
    validate_input(data)

    score = 0.0
    score_upper = 0.0
    unknowns: list[str] = []

    for key, weight in COMMERCIAL_WEIGHTS.items():
        val = data[key]
        if val is None:
            unknowns.append(key)
            score_val = 1
            upper_val = 5
        else:
            score_val = val
            upper_val = val
        score += ((score_val - 1) / 4.0) * weight
        score_upper += ((upper_val - 1) / 4.0) * weight

    founder_total = 0
    founder_fit_incomplete = False
    for key in FOUNDER_KEYS:
        val = data[key]
        if val is None:
            unknowns.append(key)
            founder_fit_incomplete = True
        else:
            founder_total += val

    if founder_total <= 4:
        founder_fit = "Low"
    elif founder_total <= 7:
        founder_fit = "Medium"
    else:
        founder_fit = "High"

    confidence: str = data["confidence"]
    blocker: bool = data["blocker"]
    web_access: bool = data["web_access"]
    conf_ge_medium = CONFIDENCE_RANK[confidence] >= CONFIDENCE_RANK["Medium"]

    problem = data["problem"]
    demand = data["demand"]
    access = data["access"]
    differentiation = data["differentiation"]

    # First match wins.
    if blocker or (web_access and score_upper < 40 and conf_ge_medium):
        verdict = "Stop"
    elif not web_access:
        verdict = "Investigate"
    elif (
        problem is not None
        and problem >= 4
        and conf_ge_medium
        and any(v is not None and v <= 2 for v in (demand, access, differentiation))
    ):
        verdict = "Pivot"
    elif (
        score >= 70
        and demand is not None
        and demand >= 3
        and conf_ge_medium
        and FIT_RANK[founder_fit] >= FIT_RANK["Medium"]
    ):
        verdict = "Go to paid test"
    else:
        verdict = "Investigate"

    return {
        "score": round(score, 2),
        "score_upper": round(score_upper, 2),
        "unknowns": unknowns,
        "founder_fit": founder_fit,
        "founder_fit_incomplete": founder_fit_incomplete,
        "confidence": confidence,
        "verdict": verdict,
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("Usage: python scripts/score.py <input.json>", file=sys.stderr)
        return 2

    path = Path(args[0])
    try:
        raw = path.read_text(encoding="utf-8")
        data = json.loads(raw)
        result = evaluate(data)
    except FileNotFoundError:
        print(f"Error: file not found: {path}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as exc:
        print(f"Error: invalid JSON: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
