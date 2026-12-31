# Contributing

Thank you for your interest in contributing to `startup-opportunity-research`.

## Before You Contribute

By submitting a pull request, patch, issue, or other contribution, you agree to the terms in [LICENSE](LICENSE), including that the copyright holder may use, modify, merge, distribute, and license your contribution under both the repository's Custom Non-Commercial License and any future commercial license.

## Workflow

1. Fork the repository and create a branch from `main`.
2. Make your changes focused and minimal.
3. Keep `SKILL.md` under 200 lines (routing and workflow only; put detail in `references/`).
4. Run the unit tests before opening a pull request:
   ```bash
   python -m unittest discover -s tests -v
   ```
5. Open a pull request describing what changed and why.

## Reporting Issues

Open a GitHub issue with:
- The mode used (`Discover`, `Evaluate`, or `Validate`)
- Expected vs. actual behavior
- Steps or minimal input JSON to reproduce (for `scripts/score.py` issues)
