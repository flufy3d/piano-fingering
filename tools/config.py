"""Paths and external programs. Override a program with an environment variable of the same name."""
import os, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://flufy3d.github.io/piano-fingering/"
REPO_URL = "https://github.com/flufy3d/piano-fingering"


def program(env, *candidates):
    for c in (os.environ.get(env), *candidates):
        found = c and (shutil.which(c) or (c if Path(c).exists() else None))
        if found:
            return str(found)
    raise SystemExit(f"{env} not found: install it, or set the environment variable {env} to its full path")


def musescore():
    return program("MUSESCORE", "C:/Program Files/MuseScore 4/bin/MuseScore4.exe", "/Applications/MuseScore 4.app/Contents/MacOS/mscore", "mscore4portable", "mscore", "musescore4", "musescore")


def ffmpeg():
    return program("FFMPEG", "ffmpeg")


def node():
    return program("NODE", "node")
