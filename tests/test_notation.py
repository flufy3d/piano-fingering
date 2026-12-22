"""python -X utf8 -m unittest discover tests"""
import sys, tempfile, unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from musicxml import read_fingers, write_xml
from notation import ScoreError, accidentals, inherit, load, midi, parse


class Notation(unittest.TestCase):
    def test_durations_and_positions(self):
        ev = parse(["C4/s D4/s E4/e F4/E G4/s A4/h", "r/W"], 8)
        self.assertEqual([e["t"] for e in ev], [0, .5, 1, 2, 3.5, 4, 8])
        self.assertEqual(ev[-1]["len"], 8)

    def test_all_mistakes_are_reported_together(self):
        with self.assertRaises(ScoreError) as c:
            parse(["C4 D4 E4", "E4+C4/w", "C4+E4/w=1", "H4/w", "C4/w=6"], 8)
        for bar in (1, 2, 3, 4, 5):
            self.assertIn(f"bar {bar}:", str(c.exception))

    def test_pitch(self):
        self.assertEqual([midi(p) for p in ("C4", "Bb3", "F#5", "A0")], [60, 58, 78, 21])

    def test_inherit_repeated_chord_and_tie(self):
        ev = parse(["C4+E4/h=1,3 C4+E4/h~", "C4+E4/w"], 8)
        inherit(ev, 8, False)
        self.assertEqual([(e["f"], e["src"]) for e in ev], [([1, 3], "printed"), ([1, 3], "inherited"), ([1, 3], "tied")])

    def test_accidentals(self):
        ev = parse(["F#4/h F4/h", "F4/h F#4/h"], 8)
        accidentals(ev, {1: 1})
        self.assertEqual([e["acc"][0] for e in ev], [None, "natural", "natural", "sharp"])

    def test_musicxml_round_trip(self):
        T = load("_template")
        rh, lh = parse(T.RH, T.bar), parse(T.LH, T.bar)
        T.CLEFS = {3: {"L": "G"}}
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.musicxml"
            write_xml(T, rh, lh, f)
            got, xml = read_fingers(f, T.bar), ET.parse(f).getroot()
        want = {(s, e["t"], midi(p)): e["f"][i] for s, ev in ((1, rh), (2, lh)) for e in ev if e["f"] for i, p in enumerate(e["ps"])}
        self.assertEqual(got, want)
        self.assertEqual([c.findtext("sign") for c in xml.iter("clef")], ["G", "F", "G"])

    def test_every_song_is_valid(self):
        for d in (ROOT / "songs").iterdir():
            T = load(d.name)
            parse(T.RH, T.bar, d.name + " RH"), parse(T.LH, T.bar, d.name + " LH")


if __name__ == "__main__":
    unittest.main()
