"""Events -> MusicXML for MuseScore and PianoPlayer, and fingers back out of an annotated MusicXML."""
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
from notation import SEMI, accidentals, alter, dynamic

DIV = 8                                    # MusicXML divisions per quarter: enough for 32nds
TYPE = {"t": ("32nd", 0), "s": ("16th", 0), "e": ("eighth", 0), "E": ("eighth", 1), "q": ("quarter", 0), "D": ("quarter", 1), "h": ("half", 0), "d": ("half", 1), "w": ("whole", 0)}
COLOR = {"printed": "#000000", "inherited": "#1D4ED8", "derived": "#D62828"}


def clef(hand, sign):
    return f'<clef number="{"RL".index(hand) + 1}"><sign>{sign}</sign><line>{dict(G=2, F=4)[sign]}</line></clef>'


def note_xml(e, staff, use):
    out = []
    ty, dots = TYPE.get(e["d"], ("", 0))
    for i, p in enumerate(e["ps"] or [None]):
        x = "<note>" + (f'<grace slash="{"yes" if e["grace"] == "gs:" else "no"}"/>' if e["grace"] else "") + ("<chord/>" if i else "")
        if p is None:
            x += '<rest measure="yes"/>' if e["d"] == "W" else "<rest/>"
        else:
            x += f"<pitch><step>{p[0]}</step>{f'<alter>{alter(p)}</alter>' if alter(p) else ''}<octave>{p[-1]}</octave></pitch>"
        x += "" if e["grace"] else f"<duration>{round(e['len'] * DIV / 2)}</duration>"
        if e["grace"]:
            ty, dots = "eighth" if e["grace"] == "gs:" else "16th", 0
        start = "~" in e["fl"]
        if p:
            x += '<tie type="stop"/>' * e["tied"] + '<tie type="start"/>' * start
        x += f"<voice>{1 if staff == 1 else 5}</voice>" + (f"<type>{ty}</type>" if ty else "") + "<dot/>" * dots
        x += f"<accidental>{e['acc'][i]}</accidental>" if p and e["acc"][i] else ""
        x += f"<staff>{staff}</staff>"
        n = ""
        if p:
            n += '<tied type="stop"/>' * e["tied"] + '<tied type="start"/>' * start
        if not i:
            n += '<slur type="stop" number="1"/>' * (")" in e["fl"]) + '<slur type="start" number="1"/>' * ("(" in e["fl"])
        if p and e["f"] and not e["tied"] and use(e):
            pl = "above" if staff == 1 else "below"
            n += f'<technical><fingering placement="{pl}" color="{COLOR[e["src"]]}">{e["f"][i]}</fingering>'
            n += f'<fingering substitution="yes" placement="{pl}">{e["sub"]}</fingering>' * bool(e["sub"]) + "</technical>"
        if not i:
            a = "<staccato/>" * ("." in e["fl"]) + "<accent/>" * (">" in e["fl"]) + '<strong-accent type="up"/>' * ("v" in e["fl"])
            n += f"<articulations>{a}</articulations>" if a else ""
            n += '<fermata type="upright"/>' * ("^" in e["fl"])
        out.append(x + (f"<notations>{n}</notations>" if n else "") + "</note>")
    return "".join(out)


def direction(place, inner, staff=1):
    return f'<direction placement="{place}"><direction-type>{inner}</direction-type><staff>{staff}</staff></direction>'


def write_xml(T, rh, lh, path, use=lambda e: True, grace=True):
    accidentals(rh, T.KEYS), accidentals(lh, T.KEYS)
    x = ('<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 4.0 Partwise//EN" '
         '"http://www.musicxml.org/dtds/partwise.dtd"><score-partwise version="4.0"><work><work-title>' + escape(T.TITLE) + '</work-title></work><identification><creator type="composer">' + escape(T.COMPOSER) + '</creator>'
         '<creator type="arranger">' + escape(T.ARRANGER) + '</creator></identification><defaults><scaling><millimeters>' + str(T.STAFF_MM) + '</millimeters><tenths>40</tenths></scaling></defaults><part-list><score-part id="P1">'
         '<part-name>Piano</part-name></score-part></part-list><part id="P1">')
    first = T.CLEFS.get(1, {})
    for b in range(1, len(T.RH) + 1):
        x += f'<measure number="{b}">' + ('<print new-page="yes"/>' if b in T.PAGE_STARTS else '<print new-system="yes"/>' if b in T.SYSTEM_STARTS else "")
        if b == 1:
            x += ('<attributes><divisions>' + str(DIV) + '</divisions><key><fifths>' + str(T.KEYS.get(1, 0)) + f'</fifths></key><time><beats>{T.BEATS}</beats><beat-type>{T.BEAT_TYPE}</beat-type>'
                  f'</time><staves>2</staves>{clef("R", first.get("R", "G"))}{clef("L", first.get("L", "F"))}</attributes><direction placement="above"><direction-type><words> </words></direction-type>'
                  f'<sound tempo="{T.TEMPO}"/></direction>')
        elif b in T.KEYS or b in T.CLEFS:
            x += "<attributes>" + (f"<key><fifths>{T.KEYS[b]}</fifths></key>" if b in T.KEYS else "") + "".join(clef(*c) for c in T.CLEFS.get(b, {}).items()) + "</attributes>"
        if b in T.WORDS:
            pl, w = T.WORDS[b]
            x += direction(pl, f'<words font-style="italic">{escape(w)}</words>', 2 if pl == "below" else 1).replace('"mid"', '"below"')
        if b in T.CRESC:
            x += direction("below", '<wedge type="crescendo"/>')
        mark, at = dynamic(T, b)
        for e in rh:
            if e["bar"] == b and (grace or not e["grace"]):
                if mark and e["pos"] == at:
                    x += direction("below", f"<dynamics><{mark}/></dynamics>")
                    mark = None
                x += note_xml(e, 1, use)
        if b in T.CRESC:
            x += direction("below", '<wedge type="stop"/>')
        x += "<backup><duration>" + str(round(T.bar * DIV / 2)) + "</duration></backup>" + "".join(note_xml(e, 2, use) for e in lh if e["bar"] == b)
        if b == len(T.RH):
            x += '<barline location="right"><bar-style>light-heavy</bar-style></barline>'
        if b in T.DOUBLE_BARS:
            x += '<barline location="right"><bar-style>light-light</bar-style></barline>'
        x += "</measure>"
    ET.fromstring((x + "</part></score-partwise>").split("?>", 1)[1])     # well-formedness
    path.write_text(x + "</part></score-partwise>", encoding="utf-8")


CIRC = {c: i + 1 for i, c in enumerate("①②③④⑤")}


def read_fingers(path, bar_len):
    """{(staff, t, midi): finger} from an annotated MusicXML"""
    r, t0, div = {}, 0, DIV
    for m in ET.parse(path).getroot().iter("measure"):
        t = on = 0
        div = int(m.findtext("attributes/divisions") or div)
        for el in m:
            if el.tag == "backup":
                t -= int(el.findtext("duration"))
            elif el.tag == "note":
                if el.find("chord") is None:
                    on, t = t, t + int(el.findtext("duration"))
                f = el.findtext("notations/technical/fingering")
                if f and el.find("pitch") is not None:
                    p = el.find("pitch")
                    k = SEMI[p.findtext("step")] + int(p.findtext("alter") or 0) + 12 * (int(p.findtext("octave")) + 1)
                    r[int(el.findtext("staff")), t0 + on * 2 / div, k] = CIRC.get(f) or int(f)
        t0 += bar_len
    return r
