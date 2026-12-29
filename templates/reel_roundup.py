"""Weekly PhD-openings ROUNDUP reel in the TEMPLATE 3 retro flyer look: "5 funded PhDs closing soon" (~35 s).
Opens with what the viewer gets, then one slide per position, then save & share. From Jan 2027 it replaces the daily openings reel.

Usage:  python3 templates/reel_roundup.py spec.json out.mp4
        python3 templates/reel_roundup.py --preview spec.json out.mp4 0.2 6 12   (frames to /tmp)
spec = {"cover": {"kicker","big","line","tab":[..2],"say"}, "cta": {same fields},
        "openings": [{"field": "CANCER\\nBIOLOGY", "name": "Prof. ...", "place": "University, Country",
                      "perk": "short line", "deadline": "20 January 2027", "say": "voice line"}, ...],
        "respell": {"written": "spoken"}}
Every position: open posting, supervisor checked on the university's own page. No links or source names.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel_openings as O  # noqa: E402


def slides(d):
    c, e, n = d["cover"], d["cta"], len(d["openings"])
    out = [{"type": "cover", "kicker": c["kicker"], "big": c["big"], "line": c["line"], "tab": c["tab"]}]
    for i, o in enumerate(d["openings"], 1):
        out.append({"type": "opening", "kicker": f"{i} of {n}", "big": o["field"],
                    "lines": [o["name"], o["place"], o["perk"]], "tab": ["Apply by", o["deadline"]]})
    out.append({"type": "cta", "kicker": e["kicker"], "big": e["big"], "line": e["line"], "tab": e["tab"]})
    return out


def voice(d):
    lines = [d["cover"]["say"]] + [o["say"] for o in d["openings"]] + [d["cta"]["say"]]
    if "name_spoken" not in d:  # reel_openings.run passes name_spoken only for the subtitle version
        for a, b in d.get("respell", {}).items():
            lines = [x.replace(a, b) for x in lines]
    return lines


if __name__ == "__main__":
    a, prev = sys.argv[1:], None
    if a[0] == "--preview":
        prev = [float(x) for x in a[3:]]; a = a[1:3]
    O.slides, O.voice = slides, voice
    spec = json.load(open(a[0]))
    spec.setdefault("name", "")
    O.run(spec, a[1], prev)
