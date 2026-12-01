import inspect
import re

import pytest
import pdtypes
import pandas as pd
from pdtypes.groupby import _with_footer_property


@pytest.fixture
def patched():
    pdtypes.patch()
    yield
    pdtypes.unpatch()


@pytest.fixture
def unpatched():
    pdtypes.unpatch()
    yield
    pdtypes.patch()


@pytest.fixture
def df():
    return pd.DataFrame({"x": [1, 1, 2, 2], "y": [1.0, 2.0, 3.0, 4.0]})


@pytest.fixture
def big_df():
    data = {}
    for i in range(100):
        data[f"v{i}"] = range(100)
    return pd.DataFrame(data).set_index(["v0", "v1"])


@pytest.fixture
def df_df():
    df1 = pd.DataFrame({"x": [1, 1, 2, 2], "y": [1, 2, 3, 4]})
    df2 = pd.DataFrame({"a": [1, 2], "b": [df1, df1]})
    return df2


@pytest.fixture
def mf():
    return pd.DataFrame(
        {"x": [1, 1, 2, 2], "y": [1, 2, 3, 4], "z": [5, 6, 7, 7]}
    ).set_index(["x", "y"])


@pytest.fixture
def gf():
    return pd.DataFrame({"x": [1, 1, 2, 2], "y": [1, 2, 3, 4]}).groupby("x")


def test_unpatched_df(unpatched, df, gf, df_df):
    assert "<int64>" not in str(df)
    assert "<int64>" not in df._repr_html_()
    # pandas v2
    mark1 = "<pandas.core.groupby.generic.DataFrameGroupBy"
    # pandas v3
    mark2 = "<pandas.api.typing.DataFrameGroupBy"
    assert mark1 in str(gf) or mark2 in str(gf)
    assert getattr(gf, "_repr_html_", None) is None
    assert "x  y" in str(df_df)


def test_patched_df(patched, df, gf, df_df, big_df):
    assert "<int64>" in str(df)
    assert "<int64>" in str(gf)
    assert "&lt;int64&gt;" in gf._repr_html_()
    assert "Groups" in str(gf)
    assert "Groups" in gf._repr_html_()
    assert "<DF 4x2>" in str(df_df)
    assert "&lt;DF 4x2&gt;" in df_df._repr_html_()
    assert "..." in str(big_df)


def test_patched_multiindex_df(patched, mf):
    assert "x y <int64>" in str(mf)
    assert str(mf).count("<int64>") == 1


def test_patched_not_affecting_original_footer(patched, df):
    gf = df.groupby("x")
    assert "Groups" in gf._repr_html_()
    assert "Groups" in str(gf)

    assert "Groups" not in df._repr_html_()
    assert "Groups" not in str(df)

    with _with_footer_property(gf, "_html_footer", "I am a DF"):
        assert "I am a DF" in df._repr_html_()
        assert "Groups" in gf._repr_html_()
        assert "I am a DF" in df._repr_html_()


def test_to_html_without_index(patched, df):
    """to_html(index=False) must not crash when patched."""
    html = df.to_html(index=False)
    assert "&lt;int64&gt;" in html


def test_to_html_without_index_empty_frame(patched):
    """The same path must work for an empty frame."""
    html = pd.DataFrame().to_html(index=False)
    assert "<table" in html


def test_multiindex_to_html_sparsify_false(patched):
    """MultiIndex HTML without sparsify must render, on every pandas minor."""
    if "sparsify" not in inspect.signature(pd.DataFrame.to_html).parameters:
        pytest.skip("to_html has no sparsify argument on this pandas")
    mi = pd.DataFrame(
        {"a": [1, 1, 2, 2], "b": [1, 2, 1, 2], "c": [10, 20, 30, 40]}
    ).set_index(["a", "b"])
    html = mi.to_html(sparsify=False)
    assert "&lt;int64&gt;" in html


def test_vertical_truncation_separator_position(patched):
    """The '...' separator row must sit after max_rows rows, not one early."""
    frame = pd.DataFrame({f"v{i}": range(30) for i in range(2)})
    with pd.option_context("display.max_rows", 10):
        html = frame._repr_html_()

    rows = re.findall(r"<tr>.*?</tr>", html, re.S)
    labels = []
    for row in rows:
        cells = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S)
        labels.append(re.sub(r"<[^>]+>", "", cells[0]).strip() if cells else "")

    assert "..." in labels, labels
    sep = labels.index("...")
    head = [x for x in labels[:sep] if x]
    tail = [x for x in labels[sep + 1 :] if x]
    assert head == ["0", "1", "2", "3", "4"], labels
    assert tail == ["25", "26", "27", "28", "29"], labels
