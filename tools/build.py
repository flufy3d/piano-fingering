"""score.py -> complete fingering -> MusicXML + PDF + animated player.

Where each finger comes from, in priority order:
  printed    engraved in the edition
  inherited  unmarked repeat of something printed (notation.inherit)
  derived    both engines agree, given everything above as anchors; otherwise a person decides in EDITORIAL
Both engines also run "blind" (no anchors) to measure how much they agree with the editor.
"""
import subprocess
from concurrent.futures import ThreadPoolExecutor
from config import ROOT, node
from engines import lumikey, pianoplayer
from engrave import engrave
from musicxml import write_xml
from notation import ScoreError, inherit, load, midi, parse

HAND = {1: "R", 2: "L"}


def keyed(hands):
    """{(staff, time, midi): (event, finger or None)} for every struck note except grace notes"""
    return {(s, e["t"], midi(p)): (e, e["f"][i] if e["f"] else None) for s, ev in hands for e in ev if not e["tied"] and not e["grace"] for i, p in enumerate(e["ps"])}


def report(ref, blind, fill):
    n = {k: sum(e["src"] == k for e, _ in ref.values()) for k in ("printed", "inherited", None)}
    print(f"notes: {len(ref)} = {n['printed']} printed + {n['inherited']} inherited + {n[None]} to derive")
    print("blind agreement with the printed fingering:")
    for name, r in blind.items():
        row = []
        for s in (1, 2):
            v = [r.get(k) == f for k, (e, f) in ref.items() if k[0] == s and e["src"] == "printed"]
            row.append(f"{HAND[s]}H {sum(v)}/{len(v)} = {sum(v) / len(v):.0%}" if v else f"{HAND[s]}H none printed")
        print(f"  {name:12}", "   ".join(row))
    want = sum(f is not None for _, f in ref.values())
    print("anchors kept:", {m: f"{sum(r.get(k) == f for k, (e, f) in ref.items() if f)}/{want}" for m, r in fill.items()})


def derive(T, hands, fill):
    decided, open_, seen = dict(T.EDITORIAL), [], set()
    for s, ev in hands:
        prev = None
        for e in ev:
            if e["ps"] and not e["f"]:
                key = (HAND[s], e["bar"], e["pos"])
                if e["tied"]:
                    e["f"] = prev["f"]
                elif e["grace"]:
                    open_.append(f"    {key}: grace note {'+'.join(e['ps'])}: write its finger in RH/LH (the engines skip grace notes)")
                else:
                    got = {m: [r.get((s, e["t"], midi(p))) for p in e["ps"]] for m, r in fill.items()}
                    a, b = got.values()
                    if key in decided:
                        e["f"], how = decided[key], f"editorial; engines {got}"
                        seen.add(key)
                    elif a == b and all(a):
                        e["f"], how = a, "both engines"
                    else:
                        open_.append(f"    {key}: {a if all(a) else b},      # {'+'.join(e['ps'])}: PianoPlayer {a if all(a) else 'silent'}, lumikey {b}")
                        continue
                    e["src"] = "derived"
                    print(f"  bar {e['bar']} {HAND[s]} {'+'.join(e['ps'])} -> {e['f']} ({how})")
            if e["ps"]:
                prev = e
    if open_:
        raise ScoreError("the engines disagree here (PianoPlayer may stay silent near the end of a piece). Decide each one, and put it in EDITORIAL with the reason as a comment:\n" + "\n".join(open_))
    if set(decided) - seen:
        raise ScoreError(f"EDITORIAL entries that match no unfingered note: {sorted(set(decided) - seen)}")
    for s, ev in hands:
        for e in ev:
            if len(e["ps"]) > 1 and (len(e["f"]) != len(e["ps"]) or e["f"] != sorted(set(e["f"]), reverse=s == 2)):
                raise ScoreError(f"unplayable chord fingering: bar {e['bar']} {HAND[s]} {e['ps']} {e['f']}")


def build(name):
    T = load(name)
    rh, lh = parse(T.RH, T.bar, "RH"), parse(T.LH, T.bar, "LH")
    T.work.mkdir(parents=True, exist_ok=True)
    write_xml(T, rh, lh, T.work / "printed_only.musicxml")          # what the edition prints, nothing added
    write_xml(T, rh, lh, T.work / "blind.musicxml", lambda e: False, grace=False)
    inherit(rh, T.bar, False), inherit(lh, T.bar, True)
    hands = [(1, rh), (2, lh)]
    write_xml(T, rh, lh, T.work / "anchored.musicxml", grace=False)
    with ThreadPoolExecutor(4) as ex:
        jobs = {}
        for tag, use in (("blind", lambda e: False), ("anchored", lambda e: True)):
            jobs[tag] = {"PianoPlayer": ex.submit(pianoplayer, T.work / f"{tag}.musicxml", T.work / f"pp_{tag}.xml", T.bar), "lumikey": ex.submit(lumikey, hands, T.work, tag, use)}
        blind, fill = [{m: f.result() for m, f in jobs[tag].items()} for tag in ("blind", "anchored")]
    report(keyed(hands), blind, fill)
    derive(T, hands, fill)
    final = T.out / f"{T.name}.musicxml"
    write_xml(T, rh, lh, final)
    engrave(T, final, hands)
    check_hands(T)


def check_hands(T):
    r = subprocess.run([node(), ROOT / "tools/player/check_hand.js", T.work / "player-data.json"], capture_output=True, text=True, encoding="utf-8")
    print("hands:", (r.stdout + r.stderr).strip())
    if r.returncode:
        raise SystemExit("hand animation check failed")
