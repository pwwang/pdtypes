# Property tests for pdtypes

General property-based tests derived from historical bug-fix commits.
They exercise the patched pandas formatters (text and HTML rendering,
truncation, patch/unpatch state, metadata preservation) and groupby footers
against arbitrary frames, column and index names, dtypes, and grouper names.

Run from the repository root:

    /home/pwwang/github/pdtypes/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q

Hypothesis tests use `@settings(max_examples=50, deadline=None, database=None,
derandomize=True)` and are offline and deterministic. `mapping.json` maps each
test to its primary fix and related commits; `MAPPING.md` is generated from it.
