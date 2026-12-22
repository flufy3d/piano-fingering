"""On the beautiful blue Danube, arr. Streabbog Op.86, ed. Eckstein (Carl Fischer).  Complete: pages 50-53, 196 bars.

Source: source/p50..p53.jpg (not in the repository). Only PRINTED fingerings are recorded here; pencil marks: see NOTES.md.
Token format: see tools/notation.py
"""

TITLE = "On the beautiful blue Danube"
COMPOSER = "Joh. Strauss (1825-1899)"
ARRANGER = "arr. L. Streabbog, Op. 86"
CREDIT = "Printed fingering after the edition of Maxwell Eckstein (Carl Fischer, 1943)"
PUBLISH = True                              # include in docs/, the public web site
BEATS, BEAT_TYPE = 3, 4
KEYS = {1: 0, 93: -1, 141: -2, 157: 0}      # bar -> sharps(+) / flats(-)
TEMPO = 170                                 # quarter notes per minute, only for playback

RH = [
    # ---- page 50
    "G4=3 r r", "G4=2 r r", "G4/d=1~", "G4 r r", "r/W", "r/W", "r/W^",
    "C4=1( E4=2 G4=4)", "G4=1> r E5+G5=3,5.", "E5+G5. r C5+E5=1,3.", "C5+E5. r C4=2",
    "C4=1( E4=2 G4=4)", "F4+G4=1,2> r F5+G5=4,5.", "F5+G5. r B4+F5=1,4.", "B4+F5. r B3=2",
    "B3=1( D4=2 A4=5)", "A4=1> r F5+A5=3,5.", "F5+A5. r B4+F5=1,4.", "B4+F5. r B3=2",
    "B3=1( D4=2 A4=5)", "A4=1> r C5+E5+A5=1,2,5.", "C5+E5+A5. r G4+C5+E5=1,3,5.", "G4+C5+E5. r C4=2",
    "C4=1( E4=2 G4=3)", "C5=5> r G5+C6=2,5", "G5+C6 r E5+G5=1,3.", "E5+G5. r C4=2",
    "C4=1( E4=2 G4=3)", "C5=5> r A5+C6=3,5.", "A5+C6. r C5+D5+A5=1,2,5.", "C5+D5+A5. r D5=2",
    "D5=1( F5=3 A5=5)", "A5/d=4~", "A5 F#5=2 G5=1", "E6/d=5>~", "E6 C6=4 E5=1",
    "E5/h=2( D5=1)", "A5/h=5( G5)", "C5=1 r/e E4+G4+C5/e=1,2,5 E4+G4+C5",
    "r E5+C6/e=1,5. r/e D5+B5/e=1,5 r/e",
    # ---- page 51
    "D5+B5/e=1,5. r/e C5+A5/e=1,5. r/e C5+A5/e. r/e", "r C5+A5/e=1,5. r/e B4+G#5/e=1,4. r/e",
    "B4+G#5/e=1,4. r/e C5+A5/e=1,5. r/e C5+A5/e. r/e", "r D5/e=1. r/e D5/e=2. r/e", "E5/h=3( D5=2)",
    "r D5/e=2. r/e D5/e=1. r/e", "A5/h=4( G5=3)",
    "r E5+C6/e=1,5. r/e D5+B5/e=1,5. r/e", "D5+B5/e. r/e C5+A5/e=1,5. r/e C5+A5/e. r/e",
    "r A5/e=3. r/e G#5+B5/e=2,4. r/e", "B5+D6/e=3,5. r/e A5+C6/e=2,4. r/e A5+C6/e. r/e",
    "r F#5/e=2. r/e A5/e=4. r/e", "A5/h=5( G5=4)", "F#5/D=3-4 E5/e=3 C5/e=2 A4/e=1",
    "E5/e=5. E5/e. E5. D5", "G4=1. r r", "G4/d~", "G4/d", "G5=5 r r",
    "C4=1( E4=2 G4=4)", "G4=1> r E5+G5=3,5.", "E5+G5. r C5+E5=1,3.",
    "C5+E5. r C4=2", "C4=1( E4=2 G4=4)", "F4+G4=1,2> r F5+G5=4,5.", "F5+G5. r B4+F5=1,4.", "B4+F5. r B3=2",
    "B3=1( D4=2 A4=5)", "A4=1> r F5+A5=3,5.",
    "F5+A5 r B4+F5=1,4.", "B4+F5. r B3=2", "B3=1( D4=2 A4=5)", "A4=1 r C5+E5+A5=1,2,5.",
    "C5+E5+A5. r G4+C5+E5=1,3,5.", "G4+C5+E5. r C4=2", "C4=1( E4=2 G4=3)", "C5=5> r G5+C6=2,5.",
    "G5+C6. r E5+G5=1,3.", "E5+G5. r C4=2", "C4=1( E4=2 G4=3)", "C5=5> r A5+C6=3,5.",
    "A5+C6. r C5+D5+A5=1,2,5.", "C5+D5+A5. r D5=2", "D5=1( F5=3 A5=5)",
    "A5/d=4~", "A5 F#5=2 G5=1", "E6/d=5>~", "E6 C6=4 E5=1", "E5/h=3( D5=2)", "A5/h=5( G5.)",
    "C5=1 r/e E4+G4+C5/e=1,2,5 E4+G4+C5", "E4+G4+C5 r C4=1(",
    # ---- page 52, F major
    "F4+A4=3,5) r F4+A4=1,3~", "F4+A4 A4+C5/D=3,5>( G4+Bb4/e)", "g:A4=3( g:Bb4=4 A4=3)( C4/e=1) r/e C4=3", "C4/h=2 C4=1(",
    "F4+A4=3,5) r F4+A4=1,2~", "F4+A4 Bb4+D5/D=3,5>( A4+C5/e)", "g:Bb4=3( g:C5=4 Bb4=3)( E4/e=1) r/e E4=2", "E4/d=1",
    "G4+Bb4=2,4 r G4+Bb4=1,2~", "G4+Bb4 C5+E5/D=3,5( Bb4+D5/e=2,4)", "gs:D5=3( F5=5>)( A4/e=1) r/e F4+A4=1,3", "F4+A4/h=2,4 F4+A4",
    "D4+G4=1,3 r D4+G4=1,3", "D4+G#4=1,4 r D4+G#4=1,4", "C#4+E4+A4/d=1,2,5~", "C#4+E4+A4 r/e A4/e=2( Bb4/e=3 A4/e)",
    "A4/e=4( G4/e F#4/e G4/e A4/e G4/e)", "G4/e=4( F4/e=3 E4/e=2 F4/e=1) C5=5~", "C5/e( Bb4/e=4) Bb4/e=3 r/e Bb4/e=2 r/e",
    "Bb4/e=4 r/e A4/e=3 r/e A4/e=2 r/e",
    "A4/e=4( G4/e F#4/e G4/e A4/e G4/e)", "G4/e=4( F4/e E4/e F4/e=1) F5=5>~", "F5/e( E5/e=4) C5+E5/e=2,4. r/e C5+E5/e=3,5. r/e",
    "Bb4+D5/e=2,4. r/e A4+C5/e=1,3. r/e A4+C5/e=3,5. r/e",
    "A4/e=4( G4/e F#4/e G4/e A4/e G4/e)", "G4/e=4( F4/e=3 E4/e=2 F4/e=1) C5=5~", "C5/e( Bb4/e=4) Bb4/e=3 r/e Bb4/e=2 r/e",
    "Bb4/e=4 r/e A4/e=3 r/e A4/e=2 r/e",
    "A4/e=4( G4/e F#4/e G4/e A4/e G4/e)", "G4/e=2( F4/e=1 A4/e=3) r/e F5/e=5 r/e", "E5/D=4( D5/e=3 Bb4/e=2 G4/e=1", "F4=2) r C5=3",
    "Bb4=2 r C5=3", "Bb4=2 r C5=1", "A5/d=5>~", "A5 G5=4( C5=1)", "A4=2 r C5=4", "A4=2 r C5=1", "G5/d=5>~", "G5 F5=4( C5=1)",
    "Bb4=2 r C5=3", "Bb4=2 r C5=1", "A5/d=5>~", "A5 G5=4 C5=1", "F5=2 G5=3 A5=4", "C6/h=5>( Bb5=4)",
    "A5/e=3. A5/e. A5. G5/e=2 C5/e=1", "F5=2( G5=3 A5=4.)",
    # ---- page 53, B flat major
    "Bb5=5( D5/D=1 F5/e=2)", "Bb5( D5/D F5/e)", "Bb5/d~", "Bb5 A5=4 G5", "A5=4( C5/D=1 F5/e=2)", "A5=4( C5/D F5/e)", "A5/d=4~", "A5 G5=3 F5",
    "E5=1( G5=2 E6=5)~", "E6 D6=4( Bb5=2)", "A5/d=1~", "A5( G5=3 F5)", "E5=1( G5=2 D6=5)~", "D6 C6=4( E5=1)", "F5/d=2~", "F5 r r",
    # coda, C major
    "G4=3 r r", "G4=2 r r", "G4/d=1~", "G4 r r", "r/W", "r/W", "r/W", "C4=1( E4=2 G4=4)", "G4=1> r E5+G5=3,5.", "E5+G5. r C5+E5=1,3.",
    "C5+E5 r C4=2", "C4=1( E4=2 G4=4)", "F4+G4=1,2 r F5+G5=4,5.", "F5+G5. r B4+F5=1,4.", "B4+F5. r B3=2",
    "B3=1( D4=2 A4=5)", "A4=1> r F5+A5=3,5.", "F5+A5. r B4+F5=1,4.", "B4+F5. r B3=2", "B3=1( D4=2 A4=5)",
    "A4=1> r C5+E5+A5=1,2,5.", "C5+E5+A5. r G4+C5+E5=1,3,5.", "G4+C5+E5. r C4=2", "C4=1( E4=2 G4=3)", "C5=5> r G5+C6=2,5.",
    "G5+C6. r E5+G5=1,3.", "E5+G5. r C4=2", "C4=1( E4=2 G4=3)", "C5=5> r A5+C6=3,5.", "A5+C6. r C5+D5+A5=1,2,5.",
    "C5+D5+A5. r D5=2", "D5=1( F5=3 A5=5)", "A5/d=4~", "A5 F#5=2 G5=1", "E6/d=5>~", "E6 C6=4 E5=1", "E5/h=2>( D5=1)", "A5/h=5>( G5)",
    "C5=1 r/e E4+G4+C5/e=1,2,5 E4+G4+C5", "E4+G4+C5 r r",
]


def oom(bass, chord, n=1):
    """oom-pah-pah bars: the first carries the printed fingering, the following n-1 do not"""
    plain = f"{bass.split('=')[0]} {chord.split('=')[0]} {chord.split('=')[0]}"
    return [f"{bass} {chord} {chord.split('=')[0]}"] + [plain] * (n - 1)


C, D, G = ("C3=5", "E3+G3=3,1"), ("D3=4", "F3+G3=2,1"), ("G2=5", "F3+G3=2,1")
C2 = ("C3=5", "E3+G3=2,1")
D7 = ("D3=5", "F#3+C4=3,1")
BC = ("C3=5", "Bb3+C4=2,1")

LH = [
    # ---- page 50
    "D4+F4=2,1 r r", "G3+D4=5,2 r r", "D4+F4/d=2,1~", "D4+F4 r r", "G3=1 r r", "F3=2 r r", "D3=4 r r^",
    "r/W", *oom(*C, 4), *oom(*D, 4), *oom(*G, 4), *oom(*C2, 8),
    *oom("F3=5", "A3+D4=3,1", 2), "F3=5 r D3=4",
    "D3=5( F3=3 A3=1)", *oom(*D), *oom(*G), *oom(*C, 2),
    "F3+A3/d=2,1", "G2+B2+F3/d=5,3,1", "C3+E3=2,1 r C3+E3", "r/W",
    # ---- page 51
    *oom(*D7, 4), *oom("G3=4", "B3+D4=2,1", 4), *oom(*D7, 4), *oom("E3=4", "G3+B3=2,1"), "C3+E3+A3/d=5,3,1>",
    *oom(*D7), "G3+B3=2,1 r r", "D4+F4/d=2,1v", "G3+D4/d=5,2v", "D4+F4=2,1 r r",
    "r/W", *oom(*C, 4), *oom(*D, 4), *oom(*G, 4), *oom(*C, 8),
    *oom("F3=5", "A3+D4=3,1", 2), "F3=5 r D3=4",
    "D3=5( F3=3 A3=1)", *oom(*D), *oom("G2=5", "F3+G3=3,1"), *oom(*C2, 2),
    "F3+A3/d=2,1", "G2+B2+F3/d=5,3,1", "C3+E3=2,1 r C3+E3", "C3+E3 r r",
    # ---- page 52, F major
    *oom("F2=5", "C3+F3+A3=5,2,1", 6), *oom(*BC, 4), *oom("F3=5", "A3+C4=3,1", 2),
    "Bb3=2 r Bb3", "Bb3 r Bb3=2", "A3=1 C#3=4 E3=2", "A2=5 r r",
    *oom("Bb2=4", "D3+G3=2,1"), *oom("C3=5", "F3+A3=2,1"), *oom("C3=5", "E3+G3+Bb3=3,2,1"), *oom("F3=4", "A3+C4=2,1"),
    *oom("Bb2=5", "D3+G3=3,1"), *oom("C3=5", "F3+A3=2,1"), *oom("C3=5", "G3+Bb3=2,1"), *oom("F3=4", "A3+C4=2,1"),
    *oom("Bb2=5", "D3+G3=3,1"), *oom("C3=4", "F3+A3=2,1"), *oom("C3=5", "E3+G3+Bb3=3,2,1"), *oom("F3=4", "A3+C4=2,1"),
    *oom("Bb2=5", "D3+G3=3,1"), "C3+F3+A3=5,2,1 r r", "C3=5 G3+Bb3=2,1 C3+E3+Bb3=5,3,1", "F3+A3=2,1 r r",
    *oom(*BC, 4), *oom("F3=4", "A3+C4=2,1", 4),
    *["C3 Bb3+C4 Bb3+C4"] * 4, "F3=4 A3+C4 A3+C4", *oom("Bb2=5", "D3+G3=3,1"), *oom("C3=5", "E3+Bb3=3,1"),
    "F3+A3=2,1 E4=2( Eb4=3)",
    # ---- page 53, B flat major
    *oom("Bb2=4", "D3+F3=2,1", 4), *oom("C3=5", "F3+A3=2,1", 4),
    *oom("C3=5", "E3+Bb3=3,1", 2), *oom("F3=4", "A3+C4=2,1", 2), *oom("C3=5", "E3+Bb3=3,1"), "C3 E3+Bb3=3,1 G3+Bb3=2,1",
    "F3+A3=3,1 F3+A3 F3+A3", "F3+A3 r r",
    # coda, C major
    "D4+F4=2,1 r r", "G3+D4=5,2 r r", "D4+F4/d=2,1~", "D4+F4 r r", "G3=1 r r", "F3=2 r r", "D3=4 r r",
    "r/W", *oom(*C, 4), *oom(*D, 4), *oom(*G, 4), *oom(*C, 8),
    *oom("F3=5", "A3+D4=3,1", 2), "F3=5 r D3=4",
    "D3=5( F3=3 A3=1)", *oom(*D), *oom(*G), *oom(*C, 2),
    "F3+A3/d=2,1>", "G2+B2+F3/d=5,3,1>", "C3+E3=2,1 r C3+E3", "C3+E3 r r",
]

PAGE_STARTS = {41, 93, 141}
SYSTEM_STARTS = {8, 16, 24, 32, 48, 55, 63, 70, 78, 85, 101, 109, 117, 125, 133, 149, 157, 167, 177, 187}
DOUBLE_BARS = {7, 39, 40, 56, 92, 108, 124, 140, 156}
# bar -> mark, or (mark, eighths after the barline)
DYNAMICS = {1: "f", 5: "p", 8: "p", 33: "ff", 37: "fz", 38: "fz", 40: "p", 44: "f", 48: "p", 52: "f", 54: "f", 85: "ff", 89: "fz", 90: "fz",
            92: ("p", 4), 107: "f", 108: ("p", 3), 125: "mf", 139: "f", 140: ("p", 2), 157: "f", 161: "p", 164: "p", 189: "ff"}
WORDS = {1: ("above", "Mouvement de Valse."), 8: ("above", "a tempo."), 9: ("below", "con pedale"), 105: ("mid", "cresc."), 157: ("above", "CODA."),
         196: ("below", "Fine")}
CRESC = {32, 84, 137, 188}

# Decisions where the two engines disagree: (hand, bar, eighth) -> fingers low -> high.  Everything else is filled automatically.
EDITORIAL = {
    ("R", 94, 5): [2, 4],      # slurred thirds stepping down from 3-5; the edition prints exactly this in bar 102
    ("R", 98, 5): [2, 4],      # same figure
    ("R", 143, 0): [5],        # Bb5 is 5 in bars 141-142 and the next note, A5, is printed 4
}
