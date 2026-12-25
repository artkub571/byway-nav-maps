"""Which roads are known to be narrow (single-track), from their
OpenStreetMap tags. Shared by the routing map (tool/router/build_graph.py)
and the twisty roads (twisty.py), so both mean the same roads.

UK riders' commonest complaint about "twisty" routes in other apps is being
sent down narrow, gravelly single-track lanes when they wanted flowing A and
B roads (App Store reviews, Dec 2026).
"""
import re

NARROW_M = 4.0  # two cars can't pass on this or less without slowing right down
PAVEMENT = ("sidewalk", "sidewalk:both", "sidewalk:left", "sidewalk:right")


def width_m(v):
    """An OpenStreetMap width in metres: "3", "3.5 m", "7'0\\"", "12 ft"; None when it isn't one."""
    v = (v or "").strip().lower()
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(m|metres?|meters?|ft|feet)?", v)
    if m:
        return float(m[1]) * (0.3048 if m[2] in ("ft", "feet") else 1)
    m = re.fullmatch(r"(\d+)\s*'\s*(?:(\d+(?:\.\d+)?)\s*(?:\"|''))?", v)
    if m:
        return int(m[1]) * 0.3048 + float(m[2] or 0) * 0.0254
    return None


def one_way(t):
    o = t.get("oneway")
    return o in ("yes", "1", "true", "-1") or (o != "no" and t.get("junction") in ("roundabout", "circular"))


def narrow(t):
    """Known to be single-track: tagged narrow or with passing places, 4 m
    wide or less, or one lane for both ways. An unclassified road said to
    have no lane markings counts too (a country lane without a centre line),
    unless its width, lanes or a pavement say it's a proper street. Most
    lanes carry none of these tags: "not narrow" only ever means "not known".
    """
    if t.get("narrow") == "yes" or t.get("passing_places") == "yes":
        return True
    w = width_m(t.get("width")) or width_m(t.get("est_width"))
    if w:
        return w <= NARROW_M
    if one_way(t):
        return False
    if t.get("lanes"):
        return t["lanes"] in ("1", "1.5")  # 1.5: how some mappers write "two cars only just"
    return (t.get("highway") == "unclassified" and t.get("lane_markings") == "no"
            and all(t.get(k, "no") in ("no", "none") for k in PAVEMENT))
