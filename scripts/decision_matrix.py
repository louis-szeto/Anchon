#!/usr/bin/env python3
"""Deterministic Weighted Decision Matrix with Hard-Veto & Weight Sensitivity.

Scores 2-5 architecture/vendor options using `sum(weight * score) / 5` where
positive integer weights sum to 100, disqualifies hard-veto violations, and
reports which weight shifts would flip the top-ranked option for the Boss.
"""

import argparse
import json
import pathlib
import sys


def evaluate(spec: dict) -> dict:
    weights: dict[str, int] = spec.get("weights", {})
    options: list[dict] = spec.get("options", [])

    if not weights or sum(weights.values()) != 100 or any(v <= 0 or not isinstance(v, int) for v in weights.values()):
        raise ValueError("Weights must be positive integers summing to exactly 100.")
    if not (2 <= len(options) <= 5):
        raise ValueError("Provide between 2 and 5 options to compare.")

    ranked = []
    disqualified = []
    for opt in options:
        name = opt["name"]
        vetoes = opt.get("hard_vetoes", [])
        scores = opt.get("scores", {})
        if vetoes:
            disqualified.append({"name": name, "hard_vetoes": vetoes})
            continue
        for k in weights:
            val = scores.get(k)
            if val is None or not (0 <= val <= 5):
                raise ValueError(f"Option '{name}' missing valid 0-5 score for criterion '{k}'.")
        total = round(sum(weights[k] * scores[k] for k in weights) / 5.0, 2)
        ranked.append({"name": name, "score": total, "scores": scores})

    ranked.sort(key=lambda x: (-x["score"], x["name"]))

    # Sensitivity check: test +/- 10-point shifts on each criterion
    flips = []
    if len(ranked) >= 2:
        base_winner = ranked[0]["name"]
        for crit in weights:
            for delta in (-10, 10):
                alt_w = dict(weights)
                if alt_w[crit] + delta <= 0:
                    continue
                alt_w[crit] += delta
                alt_scores = sorted(
                    (
                        (sum(alt_w[k] * o["scores"][k] for k in alt_w) / 5.0, o["name"])
                        for o in ranked
                    ),
                    key=lambda x: (-x[0], x[1]),
                )
                if alt_scores[0][1] != base_winner:
                    flips.append({
                        "criterion": crit,
                        "delta": delta,
                        "new_winner": alt_scores[0][1],
                    })

    tie = len(ranked) >= 2 and ranked[0]["score"] == ranked[1]["score"]
    return {
        "eligible_ranking": ranked,
        "disqualified": disqualified,
        "recommended": None if (not ranked or tie) else ranked[0]["name"],
        "tie_detected": tie,
        "sensitivity_flips": flips,
        "boss_decision_required": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate weighted architecture/vendor decision matrix.")
    parser.add_argument("spec_json", type=pathlib.Path)
    args = parser.parse_args()
    spec = json.loads(args.spec_json.read_text(encoding="utf-8"))
    result = evaluate(spec)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
