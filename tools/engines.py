"""The two fingering engines. Both take the known fingers as fixed anchors and return {(staff, time, midi): finger}."""
import hashlib, json, subprocess, sys
from pathlib import Path
from config import ROOT, node
from musicxml import read_fingers
from notation import midi


def pianoplayer(src, dst, bar_len):
    key, mark = hashlib.sha256(Path(src).read_bytes()).hexdigest(), Path(dst).with_suffix(".key")
    if Path(dst).exists() and mark.exists() and mark.read_text() == key:
        return read_fingers(dst, bar_len)
    exe = Path(sys.executable).parent / "pianoplayer.exe"
    r = subprocess.run([exe, src, "-o", dst, "-z", "--hand-size", "M"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0 and Path(dst).exists(), r.stdout + r.stderr
    mark.write_text(key)
    return read_fingers(dst, bar_len)


def lumikey(hands, work, tag, use):
    ns = [dict(left=s == 2, note=midi(p), time=e["t"] * 175, duration=e["len"] * 175,
               **({"finger": e["f"][i]} if e["f"] and use(e) else {}))
          for s, ev in hands for e in ev if not e["tied"] and not e["grace"] for i, p in enumerate(e["ps"])]
    ns.sort(key=lambda n: (n["time"], n["note"]))
    a, b = work / f"lumikey_{tag}_in.json", work / f"lumikey_{tag}_out.json"
    a.write_text(json.dumps(ns))
    subprocess.run([node(), ROOT / "tools/lumikey/predict.mjs", a, b], check=True)
    return {(2 if n["left"] else 1, n["time"] / 175, n["note"]): n["finger"] for n in json.loads(b.read_text())}
