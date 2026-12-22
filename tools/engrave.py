"""MuseScore export (PDF, SVG, note positions) and the self-contained player page."""
import json, re, subprocess
import xml.etree.ElementTree as ET
from html import escape
from config import ROOT, musescore
from notation import dynamic, midi


def engrave(T, final, hands):
    """engrave with MuseScore (PDF, SVG, note positions) and inline everything into one offline HTML file"""
    work = T.work
    for f in work.glob("sheet*"):
        f.unlink()
    job = work / "job.json"
    job.write_text(json.dumps([{"in": str(final), "out": [str(T.out / f"{T.name}.pdf"), str(work / "sheet.svg"), str(work / "sheet.spos")]}]))
    subprocess.run([musescore(), "-j", job], capture_output=True, timeout=170)
    svgs = sorted(work.glob("sheet-*.svg"), key=lambda p: int(p.stem.split("-")[1]))
    assert svgs and (work / "sheet.spos").exists(), "MuseScore export failed"
    root = ET.parse(work / "sheet.spos").getroot()
    el = {e.get("id"): e for e in root.iter("element")}
    pages = [re.sub(r"^.*?(?=<svg)", "", p.read_text(encoding="utf-8"), flags=re.S) for p in svgs]
    k = 12                                                            # spos units per svg unit, checked below
    pos, slack = [], 0
    onsets = sorted({e["t"] for _, ev in hands for e in ev if not e["grace"]})
    events = [(int(e.get("position")) * T.TEMPO / 30000, el[e.get("elid")]) for e in root.iter("event")]
    assert len(events) == len(onsets), ("engraved columns vs notes", len(events), len(onsets))
    for t, (ms, a) in zip(onsets, events):                             # MuseScore lengthens fermatas, so its clock may only run late
        assert ms - t > slack - .1, ("column out of step", t, ms)
        slack = ms - t
        pos.append([t, *(round(float(a.get(c)) / k, 1) for c in ("x", "y", "sx", "sy")), int(a.get("page"))])
    staff_y = {round(float(m), 0) for m in re.findall(r'class="StaffLines"[^>]*points="[\d.]+,([\d.]+)', pages[0])}
    assert min(abs(pos[0][2] - y) for y in staff_y) < 3, ("spos scale", pos[0], sorted(staff_y)[:3])

    notes, vel = [], .6
    level = {"pp": .35, "p": .5, "mf": .62, "f": .78, "ff": .95}
    fz = {b for b in T.DYNAMICS if dynamic(T, b)[0] == "fz"}
    for s, ev in hands:
        vel = .6
        for e in ev:
            mark, at = dynamic(T, e["bar"])
            if mark in level and e["pos"] >= at:
                vel = level[mark]
            if not e["ps"]:
                continue
            if e["tied"]:
                for n in notes[-len(e["ps"]):]:
                    n[1] += e["len"]
                continue
            v = min(1, vel + .12 * (">" in e["fl"] or "v" in e["fl"] or e["bar"] in fz and e["pos"] == 0))
            d, t = e["len"] * (.5 if "." in e["fl"] else 1), e["t"]
            if e["grace"]:                       # played just before the beat
                later = [x for x in ev[ev.index(e):] if x["t"] == t and x["grace"]]
                d, t, v = .4, t - .4 * len(later), v * .85
            if e["sub"]:                         # change of finger on a held key: second half is silent, velocity 0
                notes += [[t, d / 2, midi(e["ps"][0]), e["f"][0], s, round(v, 2), d], [t + d / 2, d / 2, midi(e["ps"][0]), int(e["sub"]), s, 0]]
                continue
            notes += [[t, d, midi(p), e["f"][i], s, round(v, 2)] for i, p in enumerate(e["ps"])]
    data = dict(title=T.TITLE, by=" · ".join(filter(None, (T.COMPOSER, T.ARRANGER))), tempo=T.TEMPO, bar=T.bar, bars=len(T.RH), beat=8 // T.BEAT_TYPE, notes=notes, pos=pos)
    (work / "player-data.json").write_text(json.dumps(data, separators=(",", ":")))
    (work / "player-sheet.html").write_text("".join(f'<div class="page">{p}</div>' for p in pages), encoding="utf-8")
    write_player(T)
    print("wrote", T.out, "| pages", len(pages), "| notes", len(notes))


def write_player(T):
    (T.out / f"{T.name}-player.html").write_text(player_html(T), encoding="utf-8")


def player_html(T, head="", nav=""):
    """one self-contained file; the web site passes extra <head> tags and links"""
    src, read = ROOT / "tools/player", lambda p: p.read_text(encoding="utf-8")
    js = "".join(re.sub(r"^if \(typeof module.*\n", "", read(src / f), flags=re.M) for f in ("keyboard.js", "hand.js", "player.js"))
    parts = {"__CSS__": read(src / "player.css"), "__JS__": js, "__TITLE__": escape(T.TITLE), "__HEAD__": head, "__NAV__": nav, "__SVG__": read(T.work / "player-sheet.html"),
             "__DATA__": read(T.work / "player-data.json"), "__SAMPLES__": read(ROOT / "tools/samples/piano.json")}
    html = read(src / "index.html")
    assert all(k in html for k in parts), "player template lost a slot"
    return re.sub("|".join(parts), lambda m: parts[m[0]], html)
