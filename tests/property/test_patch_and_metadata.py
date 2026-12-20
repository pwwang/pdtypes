"""Property tests for patch/unpatch state and horizontal-truncation metadata."""
import pandas as pd
from hypothesis import HealthCheck, given, settings, strategies as st

from strategies import COLUMN_NAMES, ensure_patched

SETTINGS = settings(
    max_examples=50,
    deadline=None,
    database=None,
    derandomize=True,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)

_MISSING = object()


class _Tibble(pd.DataFrame):
    _metadata = pd.DataFrame._metadata + ["_datar"]

    @property
    def _constructor(self):
        return _Tibble


@st.composite
def _wide_case(draw):
    max_cols = draw(st.integers(2, 4))
    ncols = max_cols + draw(st.integers(2, 4))
    names = draw(
        st.lists(COLUMN_NAMES, unique=True, min_size=ncols, max_size=ncols)
    )
    nrows = draw(st.integers(1, 3))
    data = {name: list(range(nrows)) for name in names}
    meta = draw(
        st.recursive(
            st.none() | st.booleans() | st.integers(-5, 5) | st.text(max_size=4),
            lambda children: st.dictionaries(
                st.text(max_size=3), children, max_size=2
            )
            | st.lists(children, max_size=2),
            max_leaves=4,
        )
    )
    return data, max_cols, meta


@SETTINGS
@given(ops=st.lists(st.booleans(), max_size=6))
def test_patch_unpatch_toggle_idempotent_and_hooks_agree(ops):
    """patch/unpatch are idempotent inverses that keep all formatter hooks in sync."""
    patched = ensure_patched()
    try:
        import pandas.io.formats.format as fmtmod
        import pandas.io.formats.html as htmlmod
        import pandas.io.formats.string as stringmod
        from pdtypes import patching
        from pdtypes.formatters import (
            PdtypesDataFrameFormatter,
            PdtypesGenericArrayFormatter,
            PdtypesHTMLFormatter,
            PdtypesNotebookFormatter,
            PdtypesStringFormatter,
        )

        sample = pd.DataFrame({"x": [1, 2], "y": [1.5, 2.5]})

        def assert_state(is_patched):
            if is_patched:
                assert fmtmod.DataFrameFormatter is PdtypesDataFrameFormatter
                assert fmtmod._GenericArrayFormatter is PdtypesGenericArrayFormatter
                assert fmtmod.GenericArrayFormatter is PdtypesGenericArrayFormatter
                assert htmlmod.HTMLFormatter is PdtypesHTMLFormatter
                assert htmlmod.NotebookFormatter is PdtypesNotebookFormatter
                assert stringmod.StringFormatter is PdtypesStringFormatter
                assert "<int64>" in str(sample)
                assert "&lt;int64&gt;" in sample._repr_html_()
            else:
                assert fmtmod.DataFrameFormatter is patching.DataFrameFormatter
                assert (
                    fmtmod._GenericArrayFormatter is patching.GenericArrayFormatter
                )
                assert (
                    fmtmod.GenericArrayFormatter is patching.GenericArrayFormatter
                )
                assert htmlmod.HTMLFormatter is patching.HTMLFormatter
                assert htmlmod.NotebookFormatter is patching.NotebookFormatter
                assert stringmod.StringFormatter is patching.StringFormatter
                assert "<int64>" not in str(sample)
                assert "&lt;int64&gt;" not in sample._repr_html_()

        patched.patch()
        assert_state(True)
        for should_patch in ops:
            if should_patch:
                patched.patch()
                patched.patch()
            else:
                patched.unpatch()
                patched.unpatch()
            assert_state(should_patch)
    finally:
        ensure_patched()


@SETTINGS
@given(
    inner_rows=st.integers(0, 4),
    inner_cols=st.integers(0, 3),
    outer_rows=st.integers(1, 3),
)
def test_nested_dataframe_cell_collapses_in_text_and_html(
    inner_rows, inner_cols, outer_rows
):
    """A nested DataFrame cell renders as <DF RxC> in text and escaped HTML."""
    ensure_patched()
    if inner_cols == 0:
        inner = pd.DataFrame(index=pd.RangeIndex(inner_rows))
    else:
        inner = pd.DataFrame(
            {f"i{j}": list(range(inner_rows)) for j in range(inner_cols)}
        )
    assert inner.shape == (inner_rows, inner_cols)
    outer = pd.DataFrame(
        {"id": list(range(outer_rows)), "inner": [inner] * outer_rows}
    )
    token = f"<DF {inner_rows}x{inner_cols}>"
    escaped = f"&lt;DF {inner_rows}x{inner_cols}&gt;"
    assert str(outer).count(token) == outer_rows
    assert outer._repr_html_().count(escaped) == outer_rows


@SETTINGS
@given(case=_wide_case())
def test_truncate_horizontally_metadata_contract(case):
    """Horizontal formatter truncation preserves declared _datar metadata and
    never invents _datar on frames that do not declare it."""
    ensure_patched()
    from pdtypes.formatters import PdtypesDataFrameFormatter

    data, max_cols, meta = case

    plain = pd.DataFrame(data)
    fmt_plain = PdtypesDataFrameFormatter(plain, max_cols=max_cols)
    assert fmt_plain.tr_frame.shape[1] < len(data)
    assert not hasattr(fmt_plain.tr_frame, "_datar")
    assert not hasattr(plain, "_datar")

    tibble = _Tibble(data)
    tibble._datar = meta
    fmt_tibble = PdtypesDataFrameFormatter(tibble, max_cols=max_cols)
    assert fmt_tibble.tr_frame.shape[1] < len(data)
    assert getattr(fmt_tibble.tr_frame, "_datar", _MISSING) == meta
    assert getattr(tibble, "_datar", _MISSING) == meta
