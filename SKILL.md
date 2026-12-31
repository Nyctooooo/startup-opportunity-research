---
name: startup-opportunity-research
description: >-
  Use for finding, evaluating or validating startup and small-business ideas.
  Skip for stock picking, IPO analysis, general economics questions and building
  the product.
---

# Startup Opportunity Research

## 1. Purpose and Boundaries
Help one person decide whether a business opportunity is worth testing. Research and advise; the user decides and acts.
Do not contact anyone, spend money, publish, deploy or give investment advice.

## 2. Mode Selection
Pick one mode:
- **Discover**: compare candidate problems and rank them.
- **Evaluate**: assess one idea.
- **Validate**: design the cheapest test of the riskiest assumption.

If the request fits two modes, run **Evaluate** before **Validate**.

## 3. Reference Loading
Load only the references for the active mode:
- **Discover**: `references/evidence.md`, `references/scoring.md`
- **Evaluate**: `references/evidence.md`, `references/scoring.md`, `references/economics.md`
- **Validate**: `references/validation.md` (load `references/scoring.md` only if the user supplies test results to rescore)

Load nothing else.

## 4. Inputs and Defaults
Useful inputs: geography, target customer, skills, weekly hours, capital and goal.
Ask at most 3 questions, only when the answer would change the result. Otherwise state assumptions and continue.

## 5. Mode Workflows

### Discover
1. State geography, customer segment and founder constraints.
2. Collect problem signals: complaints, job posts, tenders, paid workarounds, rule changes and competitor pricing.
3. Write each candidate as: who has what problem, how often, and what it costs them.
4. Drop candidates with a clear blocker.
5. Score the rest with `scripts/score.py`, rank them and explain why the top one beats the second.

### Evaluate
1. Restate the idea as testable assumptions about problem, buyer, price, channel and delivery.
2. Research the riskiest assumptions first.
3. Compare direct competitors, manual work, in-house solutions and doing nothing.
4. Calculate unit economics.
5. Search for reasons the idea would fail, then score it with `scripts/score.py`.

### Validate
1. Pick the assumption that is both most uncertain and most damaging if false.
2. Choose the cheapest test that observes behavior rather than opinion.
3. Set success and failure thresholds before the test runs.
4. Give the user the script, sample size, cost and duration.
5. When the user returns results, rescore with `scripts/score.py` and show what changed.

## 6. Depth Limits and Stop Rule
- **Quick (default)**: 3 candidates in Discover, at most 15 web searches, report under 1,000 words.
- **Deep (on request)**: 5 candidates in Discover, at most 40 web searches.

One search is one query, however many results it returns. Opening a result is source inspection, not another search.
Stop early when more searching is unlikely to change the verdict. Use macroeconomic data or academic papers only when they could change it.

## 7. Final Check Before Replying
In every mode:
- List unknowns.
- Confirm every `Fact` has an opened source (URL, publisher, publication date, access date).
- For **Discover** and **Evaluate**: confirm the reported score and verdict came unchanged from `scripts/score.py`, and use `assets/report-template.md`.
- For **Validate**: confirm success and failure thresholds are stated; if the user supplied results, confirm `references/scoring.md` was loaded and `scripts/score.py` was run.
