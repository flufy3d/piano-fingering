"""Render piano notes (every 3 semitones, A1..C7) with MuseScore's bundled MIT-licensed soundfont -> tools/samples/piano.json"""
import base64, json, subprocess, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from config import ffmpeg, musescore


def record():
    NOTES, SEC = list(range(33, 97, 3)), 4
    names = [("C", 0), ("C", 1), ("D", 0), ("D", 1), ("E", 0), ("F", 0), ("F", 1), ("G", 0), ("G", 1), ("A", 0), ("A", 1), ("B", 0)]
    bars = ""
    for i, n in enumerate(NOTES):
        s, a = names[n % 12]
        bars += (f'<measure number="{i+1}">' + ('<attributes><divisions>1</divisions><time><beats>4</beats><beat-type>4</beat-type></time><clef><sign>G</sign><line>2</line></clef></attributes>'
                 '<direction><direction-type><words> </words></direction-type><sound tempo="60"/></direction>' if i == 0 else "")
                 + f'<note><pitch><step>{s}</step><alter>{a}</alter><octave>{n//12-1}</octave></pitch><duration>3</duration><type>half</type><dot/></note><note><rest/><duration>1</duration><type>quarter</type></note></measure>')
    xml = f'<?xml version="1.0"?><score-partwise version="4.0"><part-list><score-part id="P1"><part-name>Piano</part-name><score-instrument id="I"><instrument-name>Piano</instrument-name></score-instrument><midi-instrument id="I"><midi-program>1</midi-program></midi-instrument></score-part></part-list><part id="P1">{bars}</part></score-partwise>'
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / "s.musicxml").write_text(xml)
        subprocess.run([musescore(), "-o", d / "s.wav", d / "s.musicxml"], capture_output=True, timeout=110)
        def cut(i):
            o = d / f"{i}.mp3"
            subprocess.run([ffmpeg(), "-v", "error", "-ss", str(i * SEC), "-t", "3.3", "-i", d / "s.wav", "-ac", "1", "-ar", "44100", "-af", "afade=t=out:st=2.7:d=0.6", "-b:a", "64k", o], check=True)
            return base64.b64encode(o.read_bytes()).decode()
        with ThreadPoolExecutor(6) as ex:
            out = dict(zip(NOTES, ex.map(cut, range(len(NOTES)))))
    p = Path(__file__).parent / "samples/piano.json"; p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(out)); print(len(out), "samples", p.stat().st_size // 1024, "KB")
