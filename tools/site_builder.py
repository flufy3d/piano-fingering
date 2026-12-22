"""docs/ for GitHub Pages: a landing page and one folder per song with PUBLISH = True. Photos and reference files never go in here."""
import shutil
from html import escape
from playwright.sync_api import sync_playwright
from config import REPO_URL, ROOT, SITE_URL
from engrave import player_html
from notation import load

DOCS = ROOT / "docs"


def social(title, text, url, image):
    return "".join(f'<meta property="og:{k}" content="{escape(v, quote=True)}">\n' for k, v in (("type", "website"), ("title", title), ("description", text), ("url", url), ("image", image))) + \
        f'<meta name="description" content="{escape(text, quote=True)}">\n<meta name="twitter:card" content="summary_large_image">\n'


def build_site():
    songs = [T for T in (load(d.name) for d in sorted((ROOT / "songs").iterdir()) if d.name != "_template" and (d / "score.py").exists()) if T.PUBLISH]
    for T in songs:
        if not (T.work / "player-data.json").exists():
            raise SystemExit(f"{T.name} is not built yet: pf build {T.name}")
    DOCS.mkdir(exist_ok=True)
    (DOCS / ".nojekyll").touch()
    keep = {T.name for T in songs}
    for d in DOCS.iterdir():
        if d.is_dir() and d.name not in keep:
            print("no longer published, removed:", d.name)
            shutil.rmtree(d)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        for T in songs:
            d, url = DOCS / T.name, SITE_URL + T.name + "/"
            d.mkdir(exist_ok=True)
            text = "钢琴指法动画：左右手手指、琴键和乐谱同步播放，可调速、分手练习、循环小节。"
            nav = f'<nav><a href="../">全部曲目</a><a href="{T.name}.pdf">指法谱 PDF</a></nav>'
            (d / "index.html").write_text(player_html(T, social(T.TITLE, text, url, url + "cover.jpg"), nav), encoding="utf-8")
            for ext in ("pdf", "musicxml"):
                shutil.copy2(T.out / f"{T.name}.{ext}", d)
            pg = b.new_page(viewport={"width": 1200, "height": 630})
            pg.goto((T.out / f"{T.name}-player.html").as_uri() + "#video")
            pg.wait_for_function("window.player")
            pg.evaluate("t => player.renderAt(t)", pg.evaluate("player.N.filter(n => n.v && n.t > player.END * .15).map(n => n.t).find(t => player.N.filter(n => n.t === t).length > 3) ?? 0") + .05)
            pg.screenshot(path=d / "cover.jpg", type="jpeg", quality=85)
            pg.close()
        b.close()
    cards = "\n".join(f'''<li><a class="cover" href="{T.name}/" tabindex="-1" aria-hidden="true"><img src="{T.name}/cover.jpg" alt="" width="1200" height="630"></a>
<h2><a href="{T.name}/">{escape(T.TITLE)}</a></h2>
<p>{escape(" · ".join(filter(None, (T.COMPOSER, T.ARRANGER))))}</p>
<p class="meta">{len(T.RH)} 小节 · <a href="{T.name}/{T.name}.pdf">指法谱 PDF</a> · <a href="{T.name}/{T.name}.musicxml">MusicXML</a></p>
{f'<p class="meta">{escape(T.CREDIT)}</p>' if T.CREDIT else ""}</li>''' for T in songs)
    page = (ROOT / "tools/site/index.html").read_text(encoding="utf-8")
    head = social("钢琴指法动画", "看着手指学钢琴：每个音用几指弹，跟着音乐一起动。", SITE_URL, SITE_URL + (songs[0].name + "/cover.jpg" if songs else ""))
    (DOCS / "index.html").write_text(page.replace("__HEAD__", head).replace("__SONGS__", cards).replace("__REPO__", REPO_URL), encoding="utf-8")
    print("docs/:", ", ".join(keep) or "no published songs", f"-> {SITE_URL}")
