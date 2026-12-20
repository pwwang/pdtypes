"""Property tests for the patched groupby renderers."""
import copy

import pandas as pd
import pytest
from hypothesis import HealthCheck, given, settings, strategies as st

from strategies import ensure_patched

SETTINGS = settings(
    max_examples=50,
    deadline=None,
    database=None,
    derandomize=True,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)

_MISSING = object()


def _grouper_names(gf):
    grouper = getattr(gf, "_grouper", None)
    if grouper is None:
        grouper = gf.grouper
    return list(grouper.names), grouper.ngroups


@st.composite
def _groupby_name_case(draw):
    nrows = draw(st.integers(2, 8))
    g_values = draw(
        st.lists(st.sampled_from([0, 1, 2]), min_size=nrows, max_size=nrows)
    )
    frame = pd.DataFrame({"g": g_values, "v": list(range(nrows))})
    keys = [
        pd.Series(
            draw(
                st.lists(
                    st.sampled_from([0, 1]), min_size=nrows, max_size=nrows
                )
            ),
            name=None,
        )
    ]
    if draw(st.booleans()):
        keys.append("g")
    if draw(st.booleans()):
        keys.append(
            pd.Series(
                draw(
                    st.lists(
                        st.sampled_from([0, 1, 2]),
                        min_size=nrows,
                        max_size=nrows,
                    )
                ),
                name=draw(st.sampled_from(["x-y", "列", "s", 0, 7])),
            )
        )
    return frame, keys


@SETTINGS
@given(case=_groupby_name_case())
def test_groupby_footer_handles_none_and_arbitrary_grouper_names(case):
    """Groupby footers stringify every grouper name (including None) consistently
    in text and HTML."""
    ensure_patched()
    frame, keys = case
    gf = frame.groupby(keys)
    names, ngroups = _grouper_names(gf)
    assert None in names
    joined = ", ".join(str(name) for name in names)
    text = str(gf)
    html = gf._repr_html_()
    assert f"[Groups: {joined} (n={ngroups})]" in text
    assert f"<p>Groups: {joined} (n={ngroups})</p>" in html
    assert "None" in text and "None" in html


@st.composite
def _footer_attrs_case(draw):
    nrows = draw(st.integers(2, 8))
    groups = draw(
        st.lists(st.sampled_from([0, 1, 2]), min_size=nrows, max_size=nrows)
    )
    frame = pd.DataFrame({"g": groups, "v": list(range(nrows))})
    text = st.text(alphabet="abcXYZ-_列 ", max_size=6)
    frame.attrs = {
        "_html_footer": draw(text),
        "_str_footer": draw(text),
        "note": draw(text),
    }
    return frame


@SETTINGS
@given(frame=_footer_attrs_case())
def test_groupby_footer_scoped_to_render_and_preserves_attrs(frame):
    """A groupby footer is confined to that render: frame attrs and temporary
    class state are untouched, including when rendering raises."""
    ensure_patched()
    snapshot = copy.deepcopy(frame.attrs)
    class_attrs_before = {
        name: pd.DataFrame.__dict__.get(name, _MISSING)
        for name in ("_html_footer", "_str_footer")
    }
    before_text = str(frame)
    before_html = frame._repr_html_()
    gf = frame.groupby("g")

    text = str(gf)
    html = gf._repr_html_()
    assert "Groups:" in text and "Groups:" in html
    assert frame.attrs == snapshot
    assert str(frame) == before_text
    assert frame._repr_html_() == before_html
    assert "Groups" not in str(frame)
    assert "Groups" not in frame._repr_html_()
    assert str(gf) == text and gf._repr_html_() == html
    for name, value in class_attrs_before.items():
        assert pd.DataFrame.__dict__.get(name, _MISSING) is value

    orig_html = pd.DataFrame._repr_html_

    def boom_html(self, *args, **kwargs):
        raise RuntimeError("boom")

    pd.DataFrame._repr_html_ = boom_html
    try:
        with pytest.raises(RuntimeError):
            gf._repr_html_()
    finally:
        pd.DataFrame._repr_html_ = orig_html
    assert frame.attrs == snapshot
    assert pd.DataFrame.__dict__.get(
        "_html_footer", _MISSING
    ) is class_attrs_before["_html_footer"]
    assert frame._repr_html_() == before_html
    assert gf._repr_html_() == html

    orig_repr = pd.DataFrame.__repr__

    def boom_repr(self, *args, **kwargs):
        raise RuntimeError("boom")

    pd.DataFrame.__repr__ = boom_repr
    try:
        with pytest.raises(RuntimeError):
            str(gf)
    finally:
        pd.DataFrame.__repr__ = orig_repr
    assert frame.attrs == snapshot
    assert pd.DataFrame.__dict__.get(
        "_str_footer", _MISSING
    ) is class_attrs_before["_str_footer"]
    assert str(frame) == before_text
    assert str(gf) == text
