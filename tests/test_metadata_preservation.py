import pandas as pd

from pdtypes.formatters import PdtypesDataFrameFormatter


class _DatarDataFrame(pd.DataFrame):
    _metadata = pd.DataFrame._metadata + ["_datar"]

    @property
    def _constructor(self):
        return _DatarDataFrame


SENTINEL = object()


def _make_frame(datar_value):
    frame = _DatarDataFrame(
        {f"c{i}": [i] for i in range(4)}
    )
    frame._datar = datar_value
    return frame


def test_metadata_preserved_on_truncation():
    frame = _make_frame({"k": 1})
    fmt = PdtypesDataFrameFormatter(frame, max_cols=2)
    assert fmt.tr_frame.shape[1] < 4
    assert fmt.tr_frame._datar == {"k": 1}


def test_metadata_none_preserved_on_truncation():
    frame = _make_frame(None)
    fmt = PdtypesDataFrameFormatter(frame, max_cols=2)
    assert fmt.tr_frame.shape[1] < 4
    assert getattr(fmt.tr_frame, "_datar", SENTINEL) is None


def test_plain_dataframe_unaffected():
    frame = pd.DataFrame({f"c{i}": [i] for i in range(4)})
    fmt = PdtypesDataFrameFormatter(frame, max_cols=2)
    assert fmt.tr_frame.shape[1] < 4
    assert not hasattr(frame, "_datar")
    assert not hasattr(fmt.tr_frame, "_datar")
