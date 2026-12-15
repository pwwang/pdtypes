import pandas.io.formats.format as fmt
import pandas.io.formats.html as html_fmt
import pandas.io.formats.string as str_fmt
import pandas as pd

import pdtypes
import pdtypes.patching as pt


def test_patch_unpatch_identity():
    # importing pdtypes calls patch() automatically; pdtypes.patching keeps
    # references to the original pandas formatter classes captured at import.
    expected = (pt.DataFrameFormatter, pt.GenericArrayFormatter, pt.HTMLFormatter, pt.NotebookFormatter, pt.StringFormatter)
    try:
        pdtypes.patch()
        pdtypes.patch()  # idempotent assignment
        assert fmt.DataFrameFormatter.__name__ == "PdtypesDataFrameFormatter"
        pdtypes.unpatch()
        assert fmt.DataFrameFormatter is expected[0]
        assert fmt.GenericArrayFormatter is expected[1]
        assert html_fmt.HTMLFormatter is expected[2]
        assert html_fmt.NotebookFormatter is expected[3]
        assert str_fmt.StringFormatter is expected[4]
        assert pd.core.groupby.DataFrameGroupBy._repr_html_ is pt.orig_dataframegroupby_repr_html_
        assert pd.core.groupby.DataFrameGroupBy.__repr__ is pt.orig_dataframegroupby__repr__
    finally:
        pdtypes.unpatch()
