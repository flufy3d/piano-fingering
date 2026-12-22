"""Render the player to MP4: frames from headless Chrome (several pages in parallel), sound from the same piano samples, joined by ffmpeg."""
import base64, subprocess, tempfile, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
from config import ffmpeg
from notation import load

FPS, WORKERS, SIZE = 30, 4, {"width": 1280, "height": 720}


def page(p, url):
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport=SIZE)
    pg.goto(url)
    pg.wait_for_function("window.player")
    pg.evaluate("document.fonts.ready")
    return b, pg


def part(i, a, z, d, url, speed, total, errors):
    try:
        with sync_playwright() as p:
            b, pg = page(p, url)
            ff = subprocess.Popen([ffmpeg(), "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-", "-c:v", "libx264",
                                   "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-threads", "2", d / f"{i}.mp4"], stdin=subprocess.PIPE)
            for k in range(a, z):
                pg.evaluate(f"player.renderAt({min(k / FPS * speed, total)})")
                ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
            ff.stdin.close()
            assert ff.wait() == 0
            b.close()
    except Exception as e:
        errors.append(e)


def video(name, pct=70):
    pct, out = int(pct), load(name).out
    speed, url, target = pct / 100, (out / f"{name}-player.html").as_uri() + "#video", out / f"{name}-{pct}pct.mp4"
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        with sync_playwright() as p:
            b, pg = page(p, url)
            total = pg.evaluate("player.END") - .001
            raw = base64.b64decode(pg.evaluate(f"player.wav({speed})"))
            b.close()
        (d / "a.pcm").write_bytes(raw)
        n = int((total / speed + 1.5) * FPS)
        cuts = [n * i // WORKERS for i in range(WORKERS + 1)]
        errors = []
        ts = [threading.Thread(target=part, args=(i, cuts[i], cuts[i + 1], d, url, speed, total, errors)) for i in range(WORKERS)]
        [t.start() for t in ts], [t.join() for t in ts]
        if errors:
            raise errors[0]
        (d / "l.txt").write_text("".join(f"file '{(d / f'{i}.mp4').as_posix()}'\n" for i in range(WORKERS)))
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", d / "l.txt", "-f", "s16le", "-ar", "44100", "-ac", "1", "-i", d / "a.pcm",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", target], check=True)
    print(target, target.stat().st_size // 1024, "KB", n, "frames")
