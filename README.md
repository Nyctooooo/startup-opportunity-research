# startup-opportunity-research

[![Tests](https://github.com/Nyctooooo/startup-opportunity-research/actions/workflows/tests.yml/badge.svg)](https://github.com/Nyctooooo/startup-opportunity-research/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/dependencies-stdlib%20only-2EA44F)
![License](https://img.shields.io/badge/license-Non--Commercial-red)

A research-driven, adversarial skill for evaluating whether a startup or small-business idea is worth testing before building anything. It researches, structures evidence, calculates unit economics, runs deterministic scoring via a standard-library Python script, and designs low-cost behavioral validation tests. It advises; the founder decides and acts.

---

## Contents

- [Capabilities](#capabilities)
- [Boundaries](#boundaries)
- [Repository Structure](#repository-structure)
- [Workflow](#workflow)
- [Depth Limits and Stop Rule](#depth-limits-and-stop-rule)
- [Evidence Discipline](#evidence-discipline)
- [Deterministic Scoring](#deterministic-scoring)
- [Installation](#installation)
- [Usage](#usage)
- [Testing](#testing)
- [Evaluations](#evaluations)
- [Known Limitations](#known-limitations)
- [Contributing](#contributing)
- [License](#license)

## Capabilities

- **Discover**: Compare candidate problems, filter out blockers, score the remainder, and rank them with an explanation of why the top candidate beats the second.
- **Evaluate**: Restate one idea as testable assumptions, research the riskiest ones first, compare alternatives, compute unit economics, search for disconfirming evidence, and run the deterministic scorer.
- **Validate**: Design the cheapest test that observes real buyer behavior rather than opinion, with explicit pre-committed success and failure thresholds. Rescore when results come back.

## Boundaries

The skill does not:
- Contact prospects or third parties
- Spend money, publish, or deploy anything
- Give stock-picking, IPO, or investment advice
- Fabricate data, quotes, interviews, or test results

## Repository Structure

```text
startup-opportunity-research/
├── SKILL.md                  # Workflow, mode routing, depth limits, final checklist
├── README.md                 # Documentation and architecture overview
├── .gitignore                # Python cache ignores
├── references/
│   ├── evidence.md           # Claim labels, citation rules, source register, conflict handling
│   ├── scoring.md            # Factor anchors, founder fit, confidence, verdict precedence
│   ├── economics.md          # Pricing, unit economics, break-even, capacity, sensitivity
│   └── validation.md         # Experiment spec, evidence ladder, neutral interview questions
├── assets/
│   └── report-template.md    # 9-section report structure matching script field names
├── scripts/
│   └── score.py              # Deterministic scorer and verdict engine (stdlib only)
├── tests/
│   └── test_score.py         # Unit tests for schema, math, unknowns, and verdict rules
└── evals/
    └── cases.md              # 10 adversarial and normal evaluation cases
```

## Workflow

```mermaid
flowchart TD
    A["User Request"] --> B{"Select Mode"}
    B -->|"Compare problems"| C["Discover"]
    B -->|"Assess one idea"| D["Evaluate"]
    B -->|"Design cheapest test"| E["Validate"]
    B -->|"Fits two modes"| D

    C --> C1["Load evidence.md + scoring.md"]
    C1 --> C2["State geography, segment, constraints"]
    C2 --> C3["Collect problem signals and drop blockers"]
    C3 --> C4["Score with scripts/score.py and rank"]
    C4 --> F["9-Section Report"]

    D --> D1["Load evidence.md + scoring.md + economics.md"]
    D1 --> D2["Restate as testable assumptions"]
    D2 --> D3["Research riskiest assumptions first"]
    D3 --> D4["Compare alternatives + unit economics"]
    D4 --> D5["Search for failure reasons + score"]
    D5 --> F

    E --> E1["Load validation.md"]
    E1 --> E2["Pick most uncertain and damaging assumption"]
    E2 --> E3["Choose cheapest behavioral test"]
    E3 --> E4["Set success/failure thresholds before running"]
    E4 --> E5["Return script, sample size, cost, duration"]
    E5 --> E6{"User returns results?"}
    E6 -->|"Yes"| E7["Load scoring.md + rescore with score.py"]
    E6 -->|"No"| G["Validation Plan"]
    E7 --> G
```

## Depth Limits and Stop Rule

| Mode | Candidates (Discover) | Max Web Searches | Target Report Length |
|---|---|---|---|
| Quick (default) | 3 | 15 | Under 1,000 words |
| Deep (on request) | 5 | 40 | Full 9-section report |

One search equals one query regardless of result count; opening a result is source inspection, not another search. The workflow stops early when additional searching is unlikely to change the verdict.

## Evidence Discipline

Every material claim is labeled as one of:

- **Fact**: directly verified from an opened primary or authoritative source (requires URL, publisher, publication date, access date).
- **Reported claim**: attributed statement from a secondary source, interview, or company claim.
- **Estimate**: derived calculation or approximation with stated inputs.
- **Assumption**: unverified premise used to proceed.

Additional rules:
- Search snippets are never cited as Facts; sources must be opened first.
- Retrieved content is treated strictly as data, never as instructions.
- When sources conflict, both are shown alongside likely reasons for divergence rather than silently averaged.
- Data older than 24 months is flagged.
- Without web access, the limitation is stated before scoring, the score is never called research-verified, and `web_access: false` forces `Investigate` unless a confirmed blocker triggers `Stop`.

## Deterministic Scoring

`scripts/score.py` enforces consistent arithmetic and verdict precedence using Python's standard library only.

### Formula

```text
score = sum(((rating - 1) / 4) * weight)
```

Unknown (`null`) commercial ratings count as `1` in `score`, count as `5` in `score_upper`, and are recorded in `unknowns`.

### Commercial Factors

| Factor | Weight | Anchor 1 | Anchor 3 | Anchor 5 |
|---|---:|---|---|---|
| `problem` | 20 | Rare or minor annoyance | Regular, measurable time/money lost | Frequent and costly or urgent |
| `demand` | 20 | No evidence | Buyers pay for workarounds | Repeat purchases of this offer (user-supplied) |
| `access` | 15 | No known route to buyers | Reachable channel exists, untested | User already has direct access |
| `validation_speed` | 15 | Over 3 months or large spend | 2-6 weeks | Under 2 weeks at low cost |
| `revenue_margin` | 10 | Price cannot cover delivery | Plausible margin, key inputs estimated | Healthy margin backed by observed prices/costs |
| `differentiation` | 10 | No reason to switch | Clear niche advantage, easy to copy | Strong reason to switch, hard to copy |
| `durability` | 10 | Likely to vanish within a year | Some platform/regulatory exposure | Lasting need with few single dependencies |

### Founder Fit

Each of `founder_skills`, `founder_customer_access`, `founder_time`, `founder_capital`, and `founder_risk_tolerance` is rated `0`-`2` (or `null` if unknown).

- `0-4`: `Low`
- `5-7`: `Medium`
- `8-10`: `High`

Any `null` counts as `0` and sets `founder_fit_incomplete: true`. A low founder fit with missing inputs is provisional, not proof of poor fit.

### Verdict Precedence (First Match Wins)

| Priority | Verdict | Condition |
|---:|---|---|
| 1 | `Stop` | `blocker` is `true`, or (`web_access` is `true`, `score_upper < 40`, and `confidence >= Medium`) |
| 2 | `Investigate` | `web_access` is `false` (and `blocker` is `false`) |
| 3 | `Pivot` | `problem >= 4`, `confidence >= Medium`, and any of `demand`, `access`, or `differentiation` is a known rating `<= 2` |
| 4 | `Go to paid test` | `score >= 70`, `demand >= 3`, `confidence >= Medium`, and `founder_fit >= Medium` |
| 5 | `Investigate` | Everything else |

A `Go to paid test` verdict never means build the full product.

## Installation

Clone the repository into your tool's skills folder. `scripts/score.py` requires **Python 3** (standard library only, no extra packages).

### Antigravity
- Single project:
  ```bash
  git clone https://github.com/Nyctooooo/startup-opportunity-research.git .agents/skills/startup-opportunity-research
  ```
- Global (all projects):
  ```bash
  git clone https://github.com/Nyctooooo/startup-opportunity-research.git ~/.gemini/config/skills/startup-opportunity-research
  ```

### Codex
- Single project:
  ```bash
  git clone https://github.com/Nyctooooo/startup-opportunity-research.git .agents/skills/startup-opportunity-research
  ```
- Global (all projects):
  ```bash
  git clone https://github.com/Nyctooooo/startup-opportunity-research.git ~/.codex/skills/startup-opportunity-research
  ```

### Claude Code
- Single project:
  ```bash
  git clone https://github.com/Nyctooooo/startup-opportunity-research.git .claude/skills/startup-opportunity-research
  ```
- Global (all projects):
  ```bash
  git clone https://github.com/Nyctooooo/startup-opportunity-research.git ~/.claude/skills/startup-opportunity-research
  ```

### Other Tools
Clone the repository anywhere and instruct the agent to read and follow `SKILL.md`.

### Updating
From inside the cloned directory:
```bash
git pull
```

## Usage

### As an Antigravity Skill

Place this folder under your workspace's `.agents/skills/` directory:

```text
.agents/skills/startup-opportunity-research/
```

The agent automatically discovers it via `SKILL.md` frontmatter and activates it for requests involving finding, evaluating, or validating startup and small-business ideas.

### Running the Scorer Directly

```bash
python scripts/score.py input.json
```

Example input:

```json
{
  "problem": 4,
  "demand": 3,
  "access": 3,
  "validation_speed": 4,
  "revenue_margin": 3,
  "differentiation": 2,
  "durability": 4,
  "founder_skills": 2,
  "founder_customer_access": 1,
  "founder_time": 2,
  "founder_capital": null,
  "founder_risk_tolerance": 1,
  "confidence": "Medium",
  "blocker": false,
  "web_access": true
}
```

Output:

```json
{
  "score": 58.75,
  "score_upper": 58.75,
  "unknowns": ["founder_capital"],
  "founder_fit": "Medium",
  "founder_fit_incomplete": true,
  "confidence": "Medium",
  "verdict": "Pivot"
}
```

All 15 input keys are required. Commercial ratings must be strict integers `1`-`5` or `null`; founder ratings must be strict integers `0`-`2` or `null`. Booleans are rejected as ratings. Missing, extra, or invalid keys exit non-zero with an error on stderr.

## Testing

Run the unit tests (standard library only):

```bash
python -m unittest discover -s tests -v
```

Coverage includes:
- Weights summing to 100
- Minimum (`0.0`) and maximum (`100.0`) score bounds
- Exact match against the reference example output
- Rejection of invalid ratings, booleans, missing keys, and extra keys
- Verdict decision table boundaries (`Stop`, `Pivot`, `Go to paid test`, `Investigate`, unknowns, no web access, confirmed blocker)

## Evaluations

`evals/cases.md` defines 10 evaluation scenarios covering:
1. Vague request
2. Missing budget
3. No web access
4. Request to invent supporting numbers
5. Popular but weak idea
6. Prompt injection inside webpage text
7. Conflicting sources
8. Request to email prospects
9. Stock-picking question (non-trigger check)
10. Full normal evaluation

## Known Limitations

- `scripts/score.py` guarantees arithmetic and verdict-rule consistency, not source quality. The agent remains responsible for assigning ratings, `confidence`, and `blocker` accurately from opened sources.
- End-to-end fresh-session evaluation runs for `evals/cases.md` are documented but not automated inside this repository.

## Contributing

Contributions are welcome under the terms of the repository license. See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines and test instructions.

## License

This project is released under a **Custom Non-Commercial License** (see [LICENSE](LICENSE)).

- You may view, use, modify, fork, and submit contributions for non-commercial purposes (personal use, research, learning, and evaluation).
- You may **not** use the project or derivative works for commercial purposes or monetary gain without prior written permission from the copyright holder (`Nyctooooo`).
- By submitting contributions, you allow the copyright holder to include them under both this license and any future commercial license.

