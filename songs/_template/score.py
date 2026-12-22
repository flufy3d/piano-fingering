"""<title>, <arranger>, <edition, year>.  Complete: pages .., .. bars.

Source: source/*.jpg.  Record only what the edition PRINTS; pencil marks and doubtful readings go to NOTES.md.
Token format: see tools/notation.py.  This example is a 4-bar exercise; replace everything.
"""

TITLE = "New song"
COMPOSER = "Composer (years)"
ARRANGER = ""
CREDIT = ""                                 # edition the printed fingering comes from; shown on the web site
PUBLISH = False                             # True = include in the public web site. Ask the owner first: is the edition in copyright?
BEATS, BEAT_TYPE = 4, 4                     # one time signature for the whole piece; fill a pickup bar up with rests in front
KEYS = {1: 0}                               # bar -> sharps(+) / flats(-)
CLEFS = {}                                  # bar -> {"L": "G"} when a hand changes clef at that barline
TEMPO = 90                                  # quarter notes per minute, only for playback

RH = [
    # ---- page 1
    "C4=1 D4=2 E4=3 F4=4", "G4/s=5( F4/s=4 E4/s=3 D4/s=2) C4/E=1 D4/s=2 E4/h=3", "F#4=4 E4 D4 G4=5", "C4+E4+G4/w=1,3,5",
]

LH = [
    # ---- page 1
    "C3+E3+G3/w=5,3,1", "C3/h=5 G3/h=1", "D3=4 A2=5 B2 D3", "C3+E3+G3/w=5,3,1",
]

PAGE_STARTS = set()                         # bars that begin a page / a system in the edition, so that the PDF lies like the book
SYSTEM_STARTS = {3}
DOUBLE_BARS = set()
DYNAMICS = {1: "mf"}                        # bar -> mark, or (mark, eighths after the barline)
WORDS = {}                                  # bar -> ("above" | "mid" | "below", text)
CRESC = set()                               # bars with a crescendo hairpin
STAFF_MM = 7.0                              # staff size of the PDF; make it smaller when pages spill over

# Decisions where the two engines disagree: (hand, bar, eighths after the barline) -> fingers low -> high, always with the reason.
EDITORIAL = {
}
