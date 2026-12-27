"""Optional asset build. Run after changing the monograms, share text or source figures."""
import argparse
import json
from pathlib import Path
from html import escape
from playwright.sync_api import sync_playwright

HOME = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--project', type=Path, required=True)
PROJECT = parser.parse_args().project.resolve()
paper = next(p for p in json.loads((HOME/'site-data/academic.json').read_text('utf8'))['publications'] if p['id']=='tangentquant')

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')
    page = browser.new_page()
    def render(body, dest, width=1200, height=630):
        page.set_viewport_size({'width':width,'height':height})
        page.set_content(f"""<!doctype html><meta charset="utf-8"><style>
          @font-face {{font-family:Lato;src:url('{(HOME/'fonts/lato-v15-regular.woff2').as_uri()}')}}
          @font-face {{font-family:Lato;font-weight:700;src:url('{(HOME/'fonts/lato-v15-bold.woff2').as_uri()}')}}
          * {{box-sizing:border-box}} body {{margin:0;color:#21252d;font-family:Lato, sans-serif}}
          .card {{height:630px;width:1200px;padding:65px 72px;display:flex;flex-direction:column;justify-content:space-between}}
          header, footer {{display:flex;align-items:center;gap:18px;font-size:27px;font-weight:700}}
          footer {{font-size:24px;color:#4c5668}} h1,h2,p {{margin:0}} h1 {{font-size:94px;letter-spacing:-3px}}
          p {{font-size:36px;line-height:1.3;margin-top:18px;color:#485264}}
        </style>{body}""")
        page.evaluate('Promise.all([...document.images].map(im=>im.decode()))')
        page.evaluate('document.fonts.ready')
        assert page.evaluate('document.body.scrollHeight<=innerHeight && document.body.scrollWidth<=innerWidth')
        page.screenshot(path=str(dest),omit_background=True)
    page.goto((HOME/'index.html').as_uri(),wait_until='domcontentloaded')
    for repo in [HOME,PROJECT]:
        for width, filename in [(64,'favicon.png'),(180,'apple-touch-icon.png')]:
            render(f'<img style="display:block" width="{width}" src="{(repo/"favicon.svg").as_uri()}">',repo/filename,width,width)
    render(f"""
      <main class="card" style="background:#fffcf7;border-top:10px solid #f49b19">
        <header><img width="58" src="{(HOME/'favicon.svg').as_uri()}">University of Science and Technology Beijing</header>
        <section style="display:flex;align-items:center;justify-content:space-between">
          <div><h1>Yifan Cui</h1><p>Efficient inference, model compression<br>and low-bit quantization</p></div>
          <img width="224" height="284" style="object-fit:cover;border-radius:12px" src="{(HOME/'images/profile/yifan-cui-ivory.webp').as_uri()}">
        </section>
        <footer><span style="background:#f49b19;width:62px;height:5px"></span>efan-cui.github.io</footer>
      </main>""",HOME/'share.png')
    render(f"""
      <main class="card" style="background:white;border-top:10px solid #17539c;padding:48px 64px">
        <header><img width="54" src="{(PROJECT/'favicon.svg').as_uri()}">TangentQuant
        <span style="margin-left:auto;color:#17539c">{escape(paper['venue'])} {paper['year']}{" · Oral" if paper['oral'] else ""}</span></header>
        <h2 style="font-size:46px;line-height:1.14;letter-spacing:-1px;color:#172237">{escape(paper['title'])}</h2>
        <img style="width:100%" src="{(PROJECT/'media/teaser.webp').as_uri()}">
      </main>""",PROJECT/'share.png')
    # The responsive preview is separate from the original figure and its full-size link.
    import base64
    for source, dest, width in [
        (PROJECT/'media/method.webp',HOME/paper['preview'],900),
        (PROJECT/'media/teaser.webp',PROJECT/'media/teaser-1200.webp',1200)]:
        page.goto(source.as_uri())
        blob = page.evaluate("""async width => {
          const img = document.images[0]; await img.decode();
          const c = document.createElement('canvas');
          c.width = width; c.height = Math.round(img.naturalHeight * width / img.naturalWidth);
          const ctx = c.getContext('2d'); ctx.imageSmoothingQuality = 'high';
          ctx.drawImage(img,0,0,c.width,c.height);
          return c.toDataURL('image/webp',0.95).split(',')[1];
        }""",width)
        dest.write_bytes(base64.b64decode(blob))
    browser.close()
