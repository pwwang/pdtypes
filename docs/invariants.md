# Implicit invariants — `pdtypes`

Scope: `pdtypes` monkey-patches pandas formatters to display dtypes.

Status legend: **proven** = step-by-step argument from cited lines (plus tests where noted); **argued-only** = argued from cited lines and/or a bounded hypothesis search, not a proof; **counterexample found** = minimized failing case saved as an `xfail` test in `tests/test_invariants.py`; **unverified** = not established.

| ID | Invariant | Location | Status | Opt-relevant | Evidence |
|----|-----------|----------|--------|--------------|----------|
| INV-1 | `patch()` is idempotent and `unpatch()` restores the exact pandas formatter classes captured at import time | `pdtypes/patching.py:26-50; pdtypes/formatters.py:1-23` | proven | No | Argument: `patch` assigns constants (30-37); repeating assigns the same objects. `unpatch` assigns the original classes imported at module import (`GenericArrayFormatter` etc., formatters.py:4-17) and original groupby repr functions (groupby.py). Passing test `test_patch_unpatch_identity`. |
| INV-2 | Patching is process-global with no locking; concurrent repro of a DataFrame while another thread calls `patch`/`unpatch` can observe mixed old/new formatter classes | `pdtypes/patching.py:26-50` | argued-only | YES — global mutation; if optimization memoizes formatted repr by dtype, patch state must be part of the key | Argument: direct assignment to module attributes `format.DataFrameFormatter`, `html.HTMLFormatter`, etc. (30-37) without a lock or version counter. Argued-only (no concurrency test). |
| INV-3 | Formatter behavior depends on pandas internal class/API names (`pandas.io.formats.format/html/string`, `DataFrameGroupBy._repr_html_`) and thus assumes a compatible pandas version | `pdtypes/patching.py:2-3, 29-37; pdtypes/formatters.py:1-17` | argued-only | No | Argument: imports and monkey-patches internal modules by name (patching.py:2-3,30-37); no pandas version check is performed at import. Version pinning across the stack is a cross-repo assumption (pipen stack currently installs pandas used by datar-pandas); flagged argued-only. |
| INV-4 | `unpatch()` leaves pandas formatters equal to their state before `patch()` only if nothing else patched them between `pdtypes` import and `unpatch()` | `pdtypes/patching.py:40-50` | argued-only | No | Argument: `unpatch` restores the symbols captured at import (formatters.py imports), not a snapshot taken at `patch()` call time; another library's later patch would be overwritten. Argued-only. |

## Details
### INV-1
- Invariant: `patch()` is idempotent and `unpatch()` restores the exact pandas formatter classes captured at import time
- Location: `pdtypes/patching.py:26-50; pdtypes/formatters.py:1-23`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: `patch` assigns constants (30-37); repeating assigns the same objects. `unpatch` assigns the original classes imported at module import (`GenericArrayFormatter` etc., formatters.py:4-17) and original groupby repr functions (groupby.py). Passing test `test_patch_unpatch_identity`.

### INV-2
- Invariant: Patching is process-global with no locking; concurrent repro of a DataFrame while another thread calls `patch`/`unpatch` can observe mixed old/new formatter classes
- Location: `pdtypes/patching.py:26-50`
- Status: **argued-only**
- Optimization relevance: YES — global mutation; if optimization memoizes formatted repr by dtype, patch state must be part of the key
- Evidence: Argument: direct assignment to module attributes `format.DataFrameFormatter`, `html.HTMLFormatter`, etc. (30-37) without a lock or version counter. Argued-only (no concurrency test).

### INV-3
- Invariant: Formatter behavior depends on pandas internal class/API names (`pandas.io.formats.format/html/string`, `DataFrameGroupBy._repr_html_`) and thus assumes a compatible pandas version
- Location: `pdtypes/patching.py:2-3, 29-37; pdtypes/formatters.py:1-17`
- Status: **argued-only**
- Optimization relevance: No
- Evidence: Argument: imports and monkey-patches internal modules by name (patching.py:2-3,30-37); no pandas version check is performed at import. Version pinning across the stack is a cross-repo assumption (pipen stack currently installs pandas used by datar-pandas); flagged argued-only.

### INV-4
- Invariant: `unpatch()` leaves pandas formatters equal to their state before `patch()` only if nothing else patched them between `pdtypes` import and `unpatch()`
- Location: `pdtypes/patching.py:40-50`
- Status: **argued-only**
- Optimization relevance: No
- Evidence: Argument: `unpatch` restores the symbols captured at import (formatters.py imports), not a snapshot taken at `patch()` call time; another library's later patch would be overwritten. Argued-only.
