# pdtypes property-test mapping

- Repo: pdtypes
- Branch: property-tests
- Base: origin/master
- Command: `/home/pwwang/github/pdtypes/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q`
- Test count: 9
- Commits mapped to tests: 8; commits without tests: 7

## `tests/property/test_html_formatters.py::test_to_html_without_index_preserves_dtype_row`

- Invariant: Rendering any DataFrame to HTML with index=False succeeds and keeps one escaped dtype marker per column.
- Primary fix: `9f5448607b68c099aaa4894303a305a0e6bae9f4`
- Pre-fix commit: `3e5ccb6c485fa3ab00de6bc8a302321361e53ddc`
- Pre-fix buggy behaviour the test should expose: to_html(index=False) raised UnboundLocalError because index_values was bound only inside the index branch and then read unconditionally.
- Related commits: `9f5448607b68c099aaa4894303a305a0e6bae9f4`
- Demonstrated: pending

## `tests/property/test_html_formatters.py::test_multiindex_html_rendering_both_sparsify_modes`

- Invariant: MultiIndex DataFrames render to HTML in both sparsify modes with one escaped dtype marker per column and no Index.format failure.
- Primary fix: `35d8bc8becbc204a9ed4386a17da30af0e215204`
- Pre-fix commit: `49c5e9300f5e223a1ba9e9d3748d006beefdfa15`
- Pre-fix buggy behaviour the test should expose: MultiIndex HTML rendering called Index.format, removed on pandas 3.x (AttributeError) and deprecated on pandas 2.2+, with no fallback on the sparsify=False path.
- Related commits: `35d8bc8becbc204a9ed4386a17da30af0e215204`, `9f5448607b68c099aaa4894303a305a0e6bae9f4`
- Demonstrated: pending

## `tests/property/test_html_formatters.py::test_vertical_truncation_separator_position`

- Invariant: Vertical HTML truncation places the single '...' separator after the expected head and tail index rows, never one row early.
- Primary fix: `9f5448607b68c099aaa4894303a305a0e6bae9f4`
- Pre-fix commit: `3e5ccb6c485fa3ab00de6bc8a302321361e53ddc`
- Pre-fix buggy behaviour the test should expose: The '...' separator row was inserted when i == tr_row_num instead of tr_row_num + 1, one data row early because i counts the added dtype row.
- Related commits: `9f5448607b68c099aaa4894303a305a0e6bae9f4`
- Demonstrated: pending

## `tests/property/test_html_formatters.py::test_patched_dtype_annotations_match_columns`

- Invariant: With patched formatters, text and HTML output annotate every column's dtype the expected number of times for arbitrary frames.
- Primary fix: `d763611c78005af7500840fc07c1da5408e3ca51`
- Pre-fix commit: `943952eaa3daa5775312bee1befcfea4a1fc4e6f`
- Pre-fix buggy behaviour the test should expose: Importing pdtypes on pandas 2.1+ failed because Mapping and List were imported from pandas formatter modules instead of typing, preventing patched rendering entirely.
- Related commits: `d763611c78005af7500840fc07c1da5408e3ca51`, `0df06f6d5151a0e02f531080deb4831c711cf015`
- Demonstrated: pending

## `tests/property/test_patch_and_metadata.py::test_patch_unpatch_toggle_idempotent_and_hooks_agree`

- Invariant: patch and unpatch are idempotent inverse operations that keep all public and private formatter hooks in agreement and toggle dtype annotations.
- Primary fix: `0df06f6d5151a0e02f531080deb4831c711cf015`
- Pre-fix commit: `0136087f54bae16d95f99ef9685cece1c86feca0`
- Pre-fix buggy behaviour the test should expose: GenericArrayFormatter was renamed/moved in pandas 2.2 and only one hook was patched, so patch/unpatch left formatter hooks inconsistent and package imports failed on newer pandas.
- Related commits: `0df06f6d5151a0e02f531080deb4831c711cf015`
- Demonstrated: pending

## `tests/property/test_patch_and_metadata.py::test_nested_dataframe_cell_collapses_in_text_and_html`

- Invariant: A DataFrame embedded in an object cell collapses to <DF RxC> in text and escaped HTML for arbitrary nested shapes.
- Primary fix: `0df06f6d5151a0e02f531080deb4831c711cf015`
- Pre-fix commit: `0136087f54bae16d95f99ef9685cece1c86feca0`
- Pre-fix buggy behaviour the test should expose: The generic array formatter relied on removed pandas 2.2 internals and did not route through the renamed GenericArrayFormatter hook, breaking nested-DataFrame collapse on pandas 2.2+.
- Related commits: `0df06f6d5151a0e02f531080deb4831c711cf015`
- Demonstrated: pending

## `tests/property/test_patch_and_metadata.py::test_truncate_horizontally_metadata_contract`

- Invariant: Horizontal formatter truncation preserves declared _datar metadata and never invents _datar on frames that do not declare it.
- Primary fix: `3ea7be4f5c1823462716b541ec56564d20889684`
- Pre-fix commit: `8a7c7d2fdc92636de0c08f258d4faee7bfbcc7cb`
- Pre-fix buggy behaviour the test should expose: The horizontal-truncation patch always set _datar = {} on the truncated frame even when the frame did not declare _datar metadata (and the earlier version restored it unconditionally).
- Related commits: `8a7c7d2fdc92636de0c08f258d4faee7bfbcc7cb`, `3ea7be4f5c1823462716b541ec56564d20889684`
- Demonstrated: pending

## `tests/property/test_groupby_formatters.py::test_groupby_footer_handles_none_and_arbitrary_grouper_names`

- Invariant: Groupby text and HTML footers stringify all grouper names, including None, and agree on names and group count.
- Primary fix: `af5f8677ac81dd1f0e793f395c757c376c860726`
- Pre-fix commit: `ddf33274f868609dc10a9149bb01c375655c9f9f`
- Pre-fix buggy behaviour the test should expose: Groupby footers used ', '.join(grouper.names), raising TypeError when a grouper name was None; older code also accessed a groupby grouper attribute removed in newer pandas.
- Related commits: `af5f8677ac81dd1f0e793f395c757c376c860726`, `0df06f6d5151a0e02f531080deb4831c711cf015`
- Demonstrated: pending

## `tests/property/test_groupby_formatters.py::test_groupby_footer_scoped_to_render_and_preserves_attrs`

- Invariant: Groupby footers are scoped to their render, preserve the frame's attrs and temporary class state, and restore it when rendering raises.
- Primary fix: `55fc9ba3d580b9a3d70ecea05a7c2bf5f3235705`
- Pre-fix commit: `a935250377c86a0b9d1daf27cce10d101bd697ab`
- Pre-fix buggy behaviour the test should expose: Groupby renderers stored footers in self.obj.attrs and deleted them afterwards, clobbering pre-existing attrs keys and leaking the footer attribute when rendering raised.
- Related commits: `55fc9ba3d580b9a3d70ecea05a7c2bf5f3235705`
- Demonstrated: pending

## Per-commit table

| sha | date | module | subject | test nodeid / reason |
| --- | --- | --- | --- | --- |
| `9f5448607b68c099aaa4894303a305a0e6bae9f4` | 2026-12-01 | pdtypes/formatters.py | fix: three rendering defects, pandas 2.0-3.0 warning cleanup | `tests/property/test_html_formatters.py::test_to_html_without_index_preserves_dtype_row` |
| `787a67cbd4d28dfa3ce7daf94ed1dd84aecddb52` | 2026-01-23 | - | ci(fix): include pandas version in pytest results filename for better traceability | reason: CI workflow only - pytest results filename change |
| `35d8bc8becbc204a9ed4386a17da30af0e215204` | 2026-01-23 | pdtypes/formatters.py | fix: handle pandas version (adopting pandas v3) differences in HTMLFormatter index formatting | `tests/property/test_html_formatters.py::test_multiindex_html_rendering_both_sparsify_modes` |
| `3ea7be4f5c1823462716b541ec56564d20889684` | 2024-03-04 | pdtypes/formatters.py | fix: patch DataFrameFormatter._truncate_horizontally to keep metadata for datar | `tests/property/test_patch_and_metadata.py::test_truncate_horizontally_metadata_contract` |
| `8a7c7d2fdc92636de0c08f258d4faee7bfbcc7cb` | 2024-03-04 | pdtypes/formatters.py | fix: patch DataFrameFormatter._truncate_horizontally to keep metadata for datar | `tests/property/test_patch_and_metadata.py::test_truncate_horizontally_metadata_contract` |
| `3d47ea6a92abd198f810fe2d1a2f8d1d94c5538e` | 2024-01-22 | - | fix: fix python3.9 support on pandas 2.0.* | reason: packaging/dependency metadata only - pyproject and lockfile, no runtime change |
| `0df06f6d5151a0e02f531080deb4831c711cf015` | 2024-01-22 | pdtypes/formatters.py | fix: adopt for pandas 2.2 (#2) | `tests/property/test_patch_and_metadata.py::test_patch_unpatch_toggle_idempotent_and_hooks_agree` |
| `0136087f54bae16d95f99ef9685cece1c86feca0` | 2023-10-07 | - | Fix CI | reason: CI workflow only |
| `d763611c78005af7500840fc07c1da5408e3ca51` | 2023-10-07 | pdtypes/formatters.py | Fix for pandas 2.1 | `tests/property/test_html_formatters.py::test_patched_dtype_annotations_match_columns` |
| `55fc9ba3d580b9a3d70ecea05a7c2bf5f3235705` | 2022-03-02 | pdtypes/groupby.py | 🐛 Fix df display not recovered after grouped df | `tests/property/test_groupby_formatters.py::test_groupby_footer_scoped_to_render_and_preserves_attrs` |
| `af5f8677ac81dd1f0e793f395c757c376c860726` | 2022-02-16 | pdtypes/groupby.py | 🚑 Fix when there is None in grouper.names | `tests/property/test_groupby_formatters.py::test_groupby_footer_handles_none_and_arbitrary_grouper_names` |
| `b748952679451fa3cdc0baf53ade713286182fc7` | 2022-01-27 | - | 💚 Fix pandas version in CI | reason: CI workflow only |
| `216430a4c271c958678973c06c6d778d998810a6` | 2022-01-27 | - | 💚 Fix pandas version in CI | reason: packaging/dependency metadata only - pyproject pandas version constraint, no runtime change |
| `80a59b4e382575e0a140445c7d527ee35b3891b4` | 2022-01-27 | - | 💚 Fix pandas version in CI | reason: packaging/dependency metadata only - CI workflow and pyproject pandas version constraint, no runtime change |
| `c0aa54d1eda5a47beb20ade718c9311fedb01c38` | 2022-01-27 | - | 💚 Fix pandas version in CI | reason: CI workflow only |

## Pre-fix verification (parent run)

Each test's `pre_fix_commit` was checked out in a temporary git worktree, `tests/property/` was copied there, and the test was run with the repository venv (`PYTHONPATH=<worktree>`). "failed" = an assertion failed on pre-fix code; "errored" = collection/import error because a symbol or API used by the test did not exist yet at the pre-fix commit. Raw results: `tests/property/verification.json`.

| test nodeid | pre-fix commit | result at pre-fix | observed |
|---|---|---|---|
| `tests/property/test_html_formatters.py::test_to_html_without_index_preserves_dtype_row` | `3e5ccb6c485fa3ab00de6bc8a302321361e53ddc` | failed (assertion) at pre-fix | E   UnboundLocalError: cannot access local variable 'index_values' where it is not associated with a value |
| `tests/property/test_html_formatters.py::test_multiindex_html_rendering_both_sparsify_modes` | `49c5e9300f5e223a1ba9e9d3748d006beefdfa15` | failed (assertion) at pre-fix | E   Failing test case: test_multiindex_html_rendering_both_sparsify_modes( |
| `tests/property/test_html_formatters.py::test_vertical_truncation_separator_position` | `3e5ccb6c485fa3ab00de6bc8a302321361e53ddc` | failed (assertion) at pre-fix | E           /home/pwwang/github/pdtypes/.venv/lib/python3.12/site-packages/pandas/core/array_algos/take.py:339 |
| `tests/property/test_html_formatters.py::test_patched_dtype_annotations_match_columns` | `943952eaa3daa5775312bee1befcfea4a1fc4e6f` | failed (assertion) at pre-fix | E   Failing test case: test_patched_dtype_annotations_match_columns( |
| `tests/property/test_patch_and_metadata.py::test_patch_unpatch_toggle_idempotent_and_hooks_agree` | `0136087f54bae16d95f99ef9685cece1c86feca0` | failed (assertion) at pre-fix | E   ImportError: cannot import name 'GenericArrayFormatter' from 'pandas.io.formats.format' (/home/pwwang/github/pdtypes/.venv/lib/python3.12/site-packages/pand |
| `tests/property/test_patch_and_metadata.py::test_nested_dataframe_cell_collapses_in_text_and_html` | `0136087f54bae16d95f99ef9685cece1c86feca0` | failed (assertion) at pre-fix | E       # The test always failed when commented parts were varied together. |
| `tests/property/test_patch_and_metadata.py::test_truncate_horizontally_metadata_contract` | `8a7c7d2fdc92636de0c08f258d4faee7bfbcc7cb` | failed (assertion) at pre-fix | E   Failing test case: test_truncate_horizontally_metadata_contract( |
| `tests/property/test_groupby_formatters.py::test_groupby_footer_handles_none_and_arbitrary_grouper_names` | `ddf33274f868609dc10a9149bb01c375655c9f9f` | failed (assertion) at pre-fix | E       case=(   g  v |
| `tests/property/test_groupby_formatters.py::test_groupby_footer_scoped_to_render_and_preserves_attrs` | `a935250377c86a0b9d1daf27cce10d101bd697ab` | failed (assertion) at pre-fix | E   Failing test case: test_groupby_footer_scoped_to_render_and_preserves_attrs( |

Summary: 9 mapped tests; failed (assertion): 9.
