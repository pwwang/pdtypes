"""Property tests for the patched HTML formatters."""
import re
from collections import Counter

import pandas as pd
import pytest
from hypothesis import HealthCheck, given, settings, strategies as st

from strategies import COLUMN_NAMES, dataframes, ensure_patched

SETTINGS = settings(
    max_examples=50,
    deadline=None,
    database=None,
    derandomize=True,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)


def _row_labels(html: str):
    rows = re.findall(r"<tr>.*?</tr>", html, re.S)
    labels = []
    for row in rows:
        cells = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S)
        labels.append(re.sub(r"<[^>]+>", "", cells[0]).strip() if cells else "")
    return labels


@SETTINGS
@given(df=dataframes())
def test_to_html_without_index_preserves_dtype_row(df):
    """to_html(index=False) succeeds for every frame and keeps every dtype marker."""
    ensure_patched()
    html = df.to_html(index=False)
    assert "<table" in html
    expected = Counter(dtype.name for dtype in df.dtypes)
    for name, count in expected.items():
        assert html.count(f"&lt;{name}&gt;") == count
    assert sum(expected.values()) == len(df.columns)


@st.composite
def _multiindex_case(draw):
    nrows = draw(st.integers(1, 6))
    nlevels = draw(st.integers(2, 3))
    ncols = draw(st.integers(1, 3))
    sparsify = draw(st.booleans())
    level_arrays = []
    for level in range(nlevels):
        if level == 0:
            values = draw(
                st.lists(st.integers(0, 3), min_size=nrows, max_size=nrows)
            )
        else:
            values = draw(
                st.lists(
                    st.sampled_from(["a", "b", "c-d", "列"]),
                    min_size=nrows,
                    max_size=nrows,
                )
            )
        level_arrays.append(values)
    names = ["idx-a", "列", "z-2"][:nlevels]
    index = pd.MultiIndex.from_arrays(level_arrays, names=names)
    column_names = ["col-1", "列c", "c-2"][:ncols]
    frame = pd.DataFrame(
        {name: list(range(nrows)) for name in column_names}, index=index
    )
    return frame, ncols, sparsify


@SETTINGS
@given(case=_multiindex_case())
def test_multiindex_html_rendering_both_sparsify_modes(case):
    """MultiIndex HTML renders in both sparsify modes with a dtype marker per column."""
    ensure_patched()
    frame, ncols, sparsify = case
    html = frame.to_html(sparsify=sparsify)
    assert "<table" in html
    assert html.count("&lt;int64&gt;") == ncols


@SETTINGS
@given(
    max_rows=st.integers(5, 12),
    extra_rows=st.integers(0, 10),
    ncols=st.integers(1, 3),
)
def test_vertical_truncation_separator_position(max_rows, extra_rows, ncols):
    """The '...' separator sits after max_rows head+tail rows, not one row early."""
    ensure_patched()
    nrows = max_rows + extra_rows
    names = ["a", "x-y", "列"][:ncols]
    frame = pd.DataFrame({name: list(range(nrows)) for name in names})
    with pd.option_context(
        "display.max_rows", max_rows, "display.min_rows", max_rows
    ):
        html = frame._repr_html_()
    assert "&lt;int64&gt;" in html
    data_labels = [label for label in _row_labels(html) if label]
    if extra_rows == 0:
        assert "..." not in data_labels
        assert data_labels == [str(i) for i in range(nrows)]
    else:
        row_num = max_rows // 2
        assert data_labels.count("...") == 1
        sep = data_labels.index("...")
        head, tail = data_labels[:sep], data_labels[sep + 1 :]
        assert head == [str(i) for i in range(row_num)]
        assert tail == [str(i) for i in range(nrows - row_num, nrows)]
        assert len(head) + len(tail) == 2 * row_num


@SETTINGS
@given(df=dataframes())
def test_patched_dtype_annotations_match_columns(df):
    """Patched text and HTML annotate each column's dtype exactly once."""
    ensure_patched()
    text = str(df)
    html = df._repr_html_()
    assert isinstance(text, str)
    assert isinstance(html, str)
    if len(df.columns):
        expected = Counter(dtype.name for dtype in df.dtypes)
        if len(df):
            for name, count in expected.items():
                assert text.count(f"<{name}>") == count
        for name, count in expected.items():
            assert html.count(f"&lt;{name}&gt;") == count
