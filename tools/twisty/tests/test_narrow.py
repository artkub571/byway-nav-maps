import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from narrow import narrow, width_m  # noqa: E402


@pytest.mark.parametrize("v,metres", [
    ("3", 3.0), ("3.5 m", 3.5), ("3.5m", 3.5), ("4 metres", 4.0), ("12 ft", 3.66), ("7'0\"", 2.13), ("6'6\"", 1.98),
    ("6'", 1.83), ("", None), (None, None), ("wide", None), ("2;3", None), ("3-4", None),
])
def test_widths(v, metres):
    assert width_m(v) == (None if metres is None else pytest.approx(metres, abs=0.01))


@pytest.mark.parametrize("tags", [
    {"highway": "unclassified", "lanes": "1"},
    {"highway": "tertiary", "lanes": "1.5"},
    {"highway": "secondary", "narrow": "yes"},
    {"highway": "primary", "passing_places": "yes", "lanes": "2"},
    {"highway": "tertiary", "width": "3.5"},
    {"highway": "residential", "est_width": "4 m"},
    {"highway": "unclassified", "lane_markings": "no"},
    {"highway": "unclassified", "lane_markings": "no", "sidewalk": "no"},
])
def test_known_to_be_single_track(tags):
    assert narrow(tags)


@pytest.mark.parametrize("tags", [
    {"highway": "unclassified"},                                     # nothing said: not known
    {"highway": "unclassified", "lanes": "2"},
    {"highway": "unclassified", "lanes": "2", "lane_markings": "no"},
    {"highway": "unclassified", "width": "5.5", "lane_markings": "no"},
    {"highway": "unclassified", "width": "5", "lanes": "1"},         # the width is the better witness
    {"highway": "unclassified", "lane_markings": "no", "sidewalk": "both"},  # an estate or business park road
    {"highway": "tertiary", "lane_markings": "no"},                  # many C roads have no centre line
    {"highway": "secondary", "lanes": "1", "oneway": "yes"},         # half of a dual carriageway, a slip road
    {"highway": "primary", "lanes": "1", "junction": "roundabout"},
    {"highway": "tertiary", "lanes": "1", "oneway": "-1"},
])
def test_not_known_to_be_narrow(tags):
    assert not narrow(tags)
