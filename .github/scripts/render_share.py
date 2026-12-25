"""Render the Open Graph card from the home page. Requires Playwright and Chromium."""
from pathlib import Path
from shutil import which
from base64 import b64encode
from playwright.sync_api import sync_playwright

site = Path(__file__).resolve().parents[2]
home = (site / "index.html").read_text()
scene = home[home.index('<svg class="journal"'):]
scene = scene[:scene.index("</svg>") + 6]
spark = home[home.index('<path id="spark"'):]
spark = spark[:spark.index("/>") + 2]
font = b64encode((site / "zen.woff2").read_bytes()).decode()
page = """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<style>
@font-face{font-family:Zen;src:url(data:font/woff2;base64,FONT) format('woff2')}
body{
  min-height:100vh;margin:0;overflow:hidden;color:#472b47;font-family:Zen,sans-serif;
  background:radial-gradient(ellipse at 14% 8%,#ffecd9,transparent 62%),
    linear-gradient(122deg,#ffc4cd,#fbbbd9 56%,#c297d1);
  --rose:#bc6784;--stem:#763e60;--table:#b7647c;--ink:#35253d;
}
.journal{position:absolute;width:1200px;left:0;top:-12px}
.cat-eyes,.moonlight use:nth-of-type(2),.moonlight circle:last-child{display:none}
.journal use[transform^="translate(130 267)"]{transform:translate(130px,286px) rotate(24deg) scale(.78)}
section{position:absolute;left:76px;top:30px}
h1{font-size:108px;line-height:1.22;letter-spacing:-5px;margin:0}
p{font-weight:bold;font-size:35px;line-height:1.35;letter-spacing:1px;margin:10px 0}
</style>
<svg width="0" height="0">SPARK</svg>
SCENE
<section><h1>Jasenon</h1><p>把日子写成猫的枕边书。</p></section></html>
""".replace("FONT",font).replace("SPARK",spark).replace("SCENE",scene)

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=which("chromium"))
    tab = browser.new_page(viewport={"width":1200,"height":630})
    tab.set_content(page)
    tab.evaluate("document.fonts.ready")
    tab.screenshot(path=site / "share.png")
    browser.close()
