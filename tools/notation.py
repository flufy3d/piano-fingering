"""The score.py format: loading, parsing, carrying printed fingerings over to unmarked repeats, accidentals.

Token:  [g:|gs:]PITCH[+PITCH..][/dur][=fingers][flags]     pitches (F#5, Bb3) and fingers both low -> high; r = rest
  g: gs:  grace note, plain / slashed (takes no time)
  dur     t 32nd, s 16th, e eighth, E dotted eighth, q quarter (default), D dotted quarter, h half, d dotted half, w whole, W whole-bar rest
  fingers 1,3,5   or 3-4 = change finger on the held key
  flags   . staccato  > accent  v marcato  ( slur start  ) slur end  ~ tie to next  ^ fermata
All times are counted in eighths.
"""
import importlib.util, re
from types import SimpleNamespace
from config import ROOT

DUR = dict(t=.25, s=.5, e=1, E=1.5, q=2, D=3, h=4, d=6, w=8)
SEMI = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
TOKEN = re.compile(r"(g:|gs:)?(r|[A-G][#b]?\d(?:\+[A-G][#b]?\d)*)(?:/([tseEqDhdwW]))?(?:=([1-5](?:,[1-5])*(?:-[1-5])?))?([.>v()~^]*)")
DEFAULTS = dict(COMPOSER="", ARRANGER="", BEATS=4, BEAT_TYPE=4, KEYS={1: 0}, CLEFS={}, TEMPO=100, PAGE_STARTS=set(), SYSTEM_STARTS=set(), DOUBLE_BARS=set(),
                DYNAMICS={}, WORDS={}, CRESC=set(), EDITORIAL={}, STAFF_MM=6.0, PUBLISH=False, CREDIT="")


class ScoreError(SystemExit):
    pass


def load(name):
    d = ROOT / "songs" / name
    if not (d / "score.py").exists():
        raise ScoreError(f"no such song: {d / 'score.py'}")
    spec = importlib.util.spec_from_file_location("score_" + name.replace("-", "_"), d / "score.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    T = SimpleNamespace(**{**DEFAULTS, **{k: v for k, v in vars(m).items() if k.isupper()}})
    T.name, T.dir, T.out, T.work = name, d, d / "output", d / "output" / "work"
    T.bar = T.BEATS * 8 // T.BEAT_TYPE
    if len(T.RH) != len(T.LH):
        raise ScoreError(f"RH has {len(T.RH)} bars but LH has {len(T.LH)}")
    return T


def alter(p):
    return p.count("#") - p.count("b")


def midi(p):
    return SEMI[p[0]] + alter(p) + 12 * (int(p[-1]) + 1)


def parse(bars, bar_len, hand="RH"):
    """list of bar strings -> list of events; every mistake in the piece is reported at once"""
    ev, t0, tie, errors = [], 0, False, []
    for b, bar in enumerate(bars, 1):
        t = 0
        for tok in bar.split():
            m = TOKEN.fullmatch(tok)
            if not m:
                errors.append(f"{hand} bar {b}: cannot read '{tok}'")
                continue
            ps = [] if m[2] == "r" else m[2].split("+")
            fs, sub = m[4], None
            if fs and "-" in fs:
                fs, sub = fs.split("-")
            f = [int(x) for x in fs.split(",")] if fs else None
            if f and len(f) != len(ps):
                errors.append(f"{hand} bar {b}: '{tok}' has {len(ps)} notes but {len(f)} fingers")
            if [midi(p) for p in ps] != sorted(midi(p) for p in ps):
                errors.append(f"{hand} bar {b}: '{tok}' must be written low to high")
            if sub and len(ps) != 1:
                errors.append(f"{hand} bar {b}: '{tok}' a change of finger works on single notes only")
            d = m[3] or "q"
            ev.append(dict(bar=b, t=t0 + t, pos=t, d=d, len=bar_len if d == "W" else DUR[d], ps=ps, f=f, sub=sub, src="printed" if f else None, fl=m[5], tied=tie, grace=m[1]))
            if m[1]:
                continue
            tie = "~" in m[5]
            t += ev[-1]["len"]
        if t != bar_len:
            errors.append(f"{hand} bar {b}: {t:g} eighths instead of {bar_len}: {bar}")
        t0 += bar_len
    if errors:
        raise ScoreError("score.py has mistakes:\n  " + "\n  ".join(errors))
    return ev


def inherit(ev, bar_len, left):
    """unmarked repeats keep the last printed fingering, the normal engraving convention: same chord, same bass note,
    same key struck again, or a bar equal to the one before"""
    last, where, prev, bars = {}, {}, None, {}
    for e in ev:
        bars.setdefault(e["bar"], []).append(e)
    for e in ev:
        if not e["ps"] or e["grace"]:
            continue
        k = tuple(e["ps"])
        if e["tied"]:
            e["f"], e["src"] = prev["f"], "tied"
        elif not e["f"]:
            mine, before = bars[e["bar"]], bars.get(e["bar"] - 1, [])
            same = [(x["pos"], x["ps"]) for x in mine] == [(x["pos"], x["ps"]) for x in before]
            twin = before[mine.index(e)]["f"] if same else None
            if twin:
                e["f"] = twin
            elif k in last and (left and (len(k) > 1 or e["pos"] == 0) or len(k) > 1 and e["bar"] - where[k] <= 1):
                e["f"] = last[k]
            elif prev and prev["ps"] == e["ps"] and prev["f"] and e["t"] - prev["t"] <= bar_len:
                e["f"] = prev["f"]
            e["src"] = "inherited" if e["f"] else None
        if e["f"]:
            last[k], where[k] = e["f"], e["bar"]
        prev = e


def accidentals(ev, keys):
    """which notes need a printed accidental: differs from key / earlier in the bar, or cancels one from the bar before"""
    key, state, before, sig, bar = 0, {}, {}, {}, 0
    for e in ev:
        if e["bar"] != bar:
            bar, before, state = e["bar"], state, {}
            key = keys.get(bar, key)
            sig = {**dict.fromkeys("FCGDAEB"[:max(key, 0)], 1), **dict.fromkeys("BEADGCF"[:max(-key, 0)], -1)}
        e["acc"] = []
        for p in e["ps"]:
            n, a = p[0] + p[-1], alter(p)
            cur = state.get(n, sig.get(p[0], 0))
            show = not e["tied"] and (a != cur or n not in state and n in before and before[n] != a)
            e["acc"].append({2: "double-sharp", 1: "sharp", 0: "natural", -1: "flat", -2: "flat-flat"}[a] if show else None)
            if show or n in state:
                state[n] = a


def dynamic(T, b):
    """(mark, eighths after the barline) in bar b, or (None, 0)"""
    d = T.DYNAMICS.get(b)
    return d if isinstance(d, tuple) else (d, 0)
