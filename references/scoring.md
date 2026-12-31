# Scoring Rules

Rate each commercial factor as an integer `1`–`5`, or `null` if unknown.
Use `scripts/score.py` to compute the score and verdict. Copy its output unchanged into the report.

## Formula
```text
score = sum(((rating - 1) / 4) * weight)
```
An unknown (`null`) commercial rating counts as `1` in `score`, counts as `5` in `score_upper`, and is listed in `unknowns`.

## Commercial Factors and Anchors

| Factor (JSON key) | Weight | 1 | 3 | 5 |
|---|---|---|---|---|
| Problem severity and frequency (`problem`) | 20 | Rare or minor annoyance | Regular, with measurable time or money lost | Frequent and costly or urgent |
| Demand and willingness to pay (`demand`) | 20 | No evidence | Buyers pay for workarounds | Repeat purchases of this offer, supplied by user |
| Customer accessibility (`access`) | 15 | No known route to buyers | A reachable channel exists, untested | User already has direct access |
| Speed of validation (`validation_speed`) | 15 | Over 3 months or large spend | 2–6 weeks | Under 2 weeks at low cost |
| Revenue and margin potential (`revenue_margin`) | 10 | Price cannot cover delivery | Plausible margin, key inputs estimated | Healthy margin backed by observed prices and costs |
| Differentiation (`differentiation`) | 10 | No reason to switch | Clear niche advantage, easy to copy | Strong reason to switch, hard to copy |
| Durability (`durability`) | 10 | Likely to vanish within a year | Some platform or regulatory exposure | Lasting need with few single dependencies |

Ratings `2` and `4` fall between the adjacent anchors.
Give one sentence and source IDs for each rating, or label it `user-provided`, `estimate` or `assumption`.

## Founder Fit
Rate each factor `0`–`2`, or `null` if unknown:
- `founder_skills`
- `founder_customer_access`
- `founder_time`
- `founder_capital`
- `founder_risk_tolerance`

Total:
- `0–4`: `Low`
- `5–7`: `Medium`
- `8–10`: `High`

An unknown founder-fit rating counts as `0`, is listed in `unknowns`, and sets `founder_fit_incomplete: true`.
A low founder fit with missing inputs is provisional, not proof of poor fit. Name the missing inputs. Never advise dropping an idea for that reason alone.

## Evidence Confidence
Ordered `Low < Medium < High`:
- **High**: at least 3 independent sources under 24 months old, including observed buyer behavior.
- **Medium**: at least 2 independent sources, one specific to the target customer and geography.
- **Low**: anything less.

## Verdict Rules (First Match Wins)
1. **Stop**: `blocker` is `true` (a legal or capital blocker with no workaround), **or** (`web_access` is `true`, `score_upper < 40`, and `confidence >= Medium`).
2. **Investigate (no web access)**: `web_access` is `false` (and `blocker` is `false`).
3. **Pivot**: `problem >= 4`, `confidence >= Medium`, and at least one of `demand`, `access` or `differentiation` is a known rating `<= 2`.
4. **Go to paid test**: `score >= 70`, `demand >= 3`, `confidence >= Medium` and `founder_fit >= Medium`.
5. **Investigate**: everything else.

A `Go to paid test` verdict never means build the full product.
