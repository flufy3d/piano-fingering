"""One entry point for everything.   Windows:  .\\pf <command> ...    elsewhere:  python -X utf8 pf.py <command> ...

  new <song>             start a song: songs/<song>/ with source/ for the photos and a score.py to fill in
  build <song>           validate score.py, work out the fingering, engrave the PDF, assemble the player, check the hands
  player <song>          only put the player page together again, after a change in tools/player/ (seconds)
  check <song>           open the built player in Chrome and test it; render the PDF pages to output/work/ for proof-reading
  video <song> [speed%]  export an MP4 (default 70)
  site                   rebuild docs/ (GitHub Pages) from every built song with PUBLISH = True
  samples                re-record the piano samples (only needed once)
"""
import re, shutil, sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))


def main(cmd="help", *args):
    if cmd == "new":
        name, = args
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
            sys.exit("song names are lower-case words joined by hyphens, e.g. fur-elise")
        d = ROOT / "songs" / name
        if d.exists():
            sys.exit(f"{d} already exists")
        shutil.copytree(ROOT / "songs/_template", d)
        (d / "source").mkdir()
        print("created", d, "\n1. put the photos in source/   2. fill in score.py   3. pf build", name)
    elif cmd == "build":
        import build
        build.build(*args)
    elif cmd == "player":
        from engrave import write_player
        from notation import load
        write_player(load(*args))
    elif cmd == "check":
        import check
        check.check(*args)
    elif cmd == "video":
        import video
        video.video(*args)
    elif cmd == "site":
        import site_builder
        site_builder.build_site()
    elif cmd == "samples":
        import samples
        samples.record()
    else:
        print(__doc__)


main(*sys.argv[1:])
