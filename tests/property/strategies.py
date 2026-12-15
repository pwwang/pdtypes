"""Shared Hypothesis strategies for pdtypes property tests."""
import pandas as pd
from hypothesis import strategies as st

COLUMN_NAMES = st.sampled_from(
    ["a", "b", "x-y", "列", "", "a b", "col_1", "ü", "with.dot"]
)
DATA_STRINGS = st.sampled_from(["", "x", "a-b", "列", "None", "a b", "0"])


def _column_series(draw, nrows):
    kind = draw(st.sampled_from(["int64", "float64", "object", "bool"]))
    if kind == "int64":
        values = draw(st.lists(st.integers(-9, 9), min_size=nrows, max_size=nrows))
        return pd.Series(values, dtype="int64")
    if kind == "float64":
        values = draw(
            st.lists(
                st.integers(-9, 9).map(float), min_size=nrows, max_size=nrows
            )
        )
        return pd.Series(values, dtype="float64")
    if kind == "bool":
        values = draw(st.lists(st.booleans(), min_size=nrows, max_size=nrows))
        return pd.Series(values, dtype="bool")
    values = draw(st.lists(DATA_STRINGS, min_size=nrows, max_size=nrows))
    return pd.Series(values, dtype="object")


@st.composite
def dataframes(draw, min_rows=0, max_rows=6, min_cols=0, max_cols=4):
    """DataFrames with rich column names, mixed dtypes and arbitrary shapes."""
    names = draw(
        st.lists(
            COLUMN_NAMES,
            unique=True,
            min_size=min_cols,
            max_size=max_cols,
        )
    )
    nrows = draw(st.integers(min_rows, max_rows))
    columns = {}
    for name in names:
        columns[name] = _column_series(draw, nrows)
    if not columns:
        return pd.DataFrame(index=pd.RangeIndex(nrows))
    return pd.DataFrame(columns)


def ensure_patched():
    """Import pdtypes lazily and ensure the patched formatters are active."""
    import pdtypes

    pdtypes.patch()
    return pdtypes
