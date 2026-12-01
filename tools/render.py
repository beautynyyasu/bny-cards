"""Render beauty_n_beast carousel cards (1080x1350) from posts.json."""
import json, sys, html, pathlib
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import emoji as EM

HANDLE = "@beauty_n_yyasu"
BRAND = "뷰티와야수"
ACCENT = "#C8FF2E"

CSS = f"""
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;background:#0D0D0D;color:#fff;
 font-family:'Noto Sans CJK KR',sans-serif;position:relative;overflow:hidden;word-break:keep-all}}
.top{{position:absolute;top:56px;left:72px;right:72px;display:flex;justify-content:space-between;
 font-size:30px;font-weight:700;letter-spacing:1px;color:#8a8a8a}}
.top b{{color:{ACCENT}}}
.foot{{position:absolute;bottom:56px;left:72px;right:72px;display:flex;justify-content:space-between;
 font-size:28px;color:#6d6d6d;font-weight:500}}
.big{{position:absolute;top:150px;left:56px;font-size:300px;font-weight:900;line-height:1;
 color:#1c1c1c;letter-spacing:-8px;white-space:nowrap}}
.tag{{display:inline-block;background:{ACCENT};color:#0D0D0D;font-size:40px;font-weight:900;padding:10px 22px;margin-bottom:34px}}
.cover{{position:absolute;left:72px;right:72px;bottom:190px}}
.headline{{font-size:92px;font-weight:900;line-height:1.22;letter-spacing:-2px;white-space:pre-line}}
.sub{{margin-top:34px;font-size:56px;font-weight:700;color:{ACCENT}}}
.bar{{width:120px;height:12px;background:{ACCENT};margin-bottom:30px}}
.wrap{{position:absolute;top:150px;left:72px;right:72px}}
.title{{font-size:72px;font-weight:900;letter-spacing:-1px;margin-bottom:50px}}
.item{{border-top:2px solid #2a2a2a;padding:34px 0}}
.item:last-child{{border-bottom:2px solid #2a2a2a}}
.ih{{display:flex;align-items:baseline;gap:22px}}
.in{{font-size:48px;font-weight:900}}
.it{{font-size:32px;font-weight:700;color:#0D0D0D;background:{ACCENT};padding:2px 14px}}
.id{{margin-top:14px;font-size:36px;line-height:1.5;color:#c9c9c9}}
.vs{{position:absolute;top:260px;bottom:190px;left:72px;right:72px;display:flex;gap:36px;align-items:stretch}}
.col{{flex:1 1 0;min-width:0;border:3px solid #2e2e2e;padding:60px 40px;display:flex;flex-direction:column;gap:30px}}
.col.a{{border-color:{ACCENT}}}
.ct{{font-size:180px;font-weight:900;line-height:1}}
.col.a .ct{{color:{ACCENT}}}
.cl{{font-size:44px;font-weight:700;line-height:1.35}}
.vsmark{{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);background:#0D0D0D;
 font-size:64px;font-weight:900;color:#fff;padding:10px 18px}}
.note{{position:absolute;left:72px;right:72px;bottom:120px;font-size:26px;color:#7a7a7a;line-height:1.4}}
.vt{{position:absolute;top:130px;left:72px;right:72px;font-size:60px;font-weight:900;letter-spacing:-1px}}
.vres{{font-size:40px;font-weight:900;color:#0D0D0D;background:{ACCENT};padding:6px 14px;align-self:flex-start;margin-top:auto}}
.col.b .vres{{background:#3a3a3a;color:#fff}}
.cta{{position:absolute;left:72px;right:72px;top:50%;transform:translateY(-50%)}}
.cta .headline{{font-size:110px}}
.cta .sub{{font-size:44px;color:#bdbdbd;white-space:pre-line;line-height:1.5;font-weight:500}}
.hero{{position:absolute;top:150px;right:36px;width:470px;height:470px;transform:rotate(-7deg);
 filter:drop-shadow(0 30px 40px rgba(0,0,0,.55))}}
.hero2{{position:absolute;top:520px;right:400px;width:190px;height:190px;transform:rotate(12deg);
 filter:drop-shadow(0 16px 24px rgba(0,0,0,.5))}}
.glow{{position:absolute;top:170px;right:60px;width:430px;height:430px;border-radius:50%;
 background:radial-gradient(circle,rgba(200,255,46,.32) 0%,rgba(200,255,46,.08) 55%,rgba(200,255,46,0) 70%)}}
.photo{{position:absolute;inset:0;background-size:cover;background-position:center}}
.photo::after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(13,13,13,.35) 0%,rgba(13,13,13,.25) 35%,rgba(13,13,13,.92) 70%,#0D0D0D 100%)}}
.photo.dim::after{{background:rgba(13,13,13,.72)}}
.ailabel{{position:absolute;top:110px;right:72px;font-size:24px;color:rgba(255,255,255,.65);background:rgba(0,0,0,.35);padding:4px 12px}}
.semo{{position:absolute;top:96px;right:56px;width:200px;height:200px;transform:rotate(8deg);
 filter:drop-shadow(0 16px 24px rgba(0,0,0,.5))}}
.title.pr{{padding-right:200px}}
.item.row{{display:flex;gap:30px;align-items:flex-start}}
.ico{{width:108px;height:108px;flex:none;margin-top:4px;filter:drop-shadow(0 8px 12px rgba(0,0,0,.45))}}
.ibody{{flex:1;min-width:0}}
.vemo{{width:150px;height:150px;filter:drop-shadow(0 12px 18px rgba(0,0,0,.5))}}
.cemo{{width:260px;height:260px;margin-bottom:30px;transform:rotate(-6deg);filter:drop-shadow(0 20px 30px rgba(0,0,0,.5))}}
.bars{{display:flex;flex-direction:column;gap:46px;margin-top:10px}}
.bl{{display:flex;justify-content:space-between;align-items:baseline;font-size:42px;font-weight:800;margin-bottom:16px}}
.bl b{{font-size:60px;font-weight:900;color:{ACCENT}}}
.bl.ref b{{color:#9a9a9a}}
.track{{height:44px;background:#1f1f1f;border-radius:22px;overflow:hidden}}
.fill{{height:100%;background:{ACCENT};border-radius:22px}}
.ref .fill{{background:#4a4a4a}}
.handle{{margin-top:60px;display:inline-block;border:3px solid {ACCENT};color:{ACCENT};font-size:48px;font-weight:900;padding:16px 30px}}
"""

def e(s):
    return html.escape(s)

def item_html(it):
    n, tg, d = it[0], it[1], it[2]
    emo = EM.img(it[3], "ico") if len(it) > 3 and it[3] else ""
    head = (f'<div class="ih"><span class="in">{e(n)}</span>'
            + (f'<span class="it">{e(tg)}</span>' if tg else "") + f'</div><div class="id">{e(d)}</div>')
    if emo:
        return f'<div class="item row">{emo}<div class="ibody">{head}</div></div>'
    return f'<div class="item">{head}</div>'


def slide_html(s, idx, total, base=pathlib.Path(".")):
    top = f'<div class="top"><span><b>{BRAND}</b></span><span>{idx}/{total}</span></div>'
    foot = f'<div class="foot"><span>{HANDLE}</span><span>꾸며라 좀 👊</span></div>'
    t = s["type"]
    semo = EM.img(s.get("emoji"), "semo")
    if t == "cover":
        bg = ""
        if s.get("photo"):
            u = EM.photo(base / s["photo"])
            if u:
                bg = f'<div class="photo" style="background-image:url({u})"></div>'
                if s.get("photo_prompt"):
                    bg += '<div class="ailabel">AI 생성 이미지</div>'
        art = ""
        if not bg and s.get("emoji"):
            art = '<div class="glow"></div>' + EM.img(s["emoji"], "hero") + EM.img(s.get("emoji2"), "hero2")
        big = "" if bg else f'<div class="big">{e(s.get("big",""))}</div>'
        body = (f'{bg}{big}{art}<div class="cover">'
                f'<div class="tag">{e(s["tag"])}</div><div class="headline">{e(s["headline"])}</div>'
                f'<div class="sub">{e(s["sub"])}</div></div>')
    elif t == "steps":
        items = "".join(item_html(it) for it in s["items"])
        body = (f'{semo}<div class="wrap"><div class="bar"></div><div class="title{" pr" if semo else ""}">{e(s["title"])}</div>'
                f'{items}</div>')
    elif t == "stat":
        mx = max(float(b[1]) for b in s["bars"]) or 1
        rows = "".join(
            f'<div class="{"ref" if len(b) > 3 and b[3] else ""}"><div class="bl {"ref" if len(b) > 3 and b[3] else ""}"><span>{e(b[0])}</span><b>{e(b[2])}</b></div>'
            f'<div class="track"><div class="fill" style="width:{max(4, float(b[1]) / mx * 100):.1f}%"></div></div></div>'
            for b in s["bars"])
        body = (f'{semo}<div class="wrap"><div class="bar"></div><div class="title{" pr" if semo else ""}">{e(s["title"])}</div>'
                f'<div class="bars">{rows}</div></div>')
    elif t == "versus":
        def col(cls, title, lines, res, emo):
            ls = "".join(f'<div class="cl">{e(l)}</div>' for l in lines)
            r = f'<div class="vres">{e(res)}</div>' if res else ""
            return f'<div class="col {cls}">{EM.img(emo, "vemo")}<div class="ct">{e(title)}</div>{ls}{r}</div>'
        vt = f'<div class="vt">{e(s["title"])}</div>' if s.get("title") else ""
        body = (f'{vt}<div class="vs">{col("a", s["a_title"], s["a_lines"], s.get("a_res"), s.get("a_emoji"))}'
                f'{col("b", s["b_title"], s["b_lines"], s.get("b_res"), s.get("b_emoji"))}'
                f'<div class="vsmark">VS</div></div>')
    elif t == "cta":
        cbg = ""
        if s.get("photo"):
            u = EM.photo(base / s["photo"])
            if u:
                cbg = f'<div class="photo dim" style="background-image:url({u})"></div>'
                if s.get("photo_prompt"):
                    cbg += '<div class="ailabel">AI 생성 이미지</div>'
        body = (f'{cbg}<div class="cta">{EM.img(s.get("emoji"), "cemo")}<div class="bar"></div><div class="headline">{e(s["headline"])}</div>'
                f'<div class="sub">{e(s["sub"])}</div><div class="handle">{HANDLE} 팔로우</div></div>')
    else:
        raise ValueError(t)
    if s.get('note'): body += f'<div class="note">{e(s["note"])}</div>'
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{top}{body}{foot}</body></html>'

def main(src, out):
    posts = json.loads(pathlib.Path(src).read_text())
    outdir = pathlib.Path(out); outdir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for post in posts:
            d = outdir / post["id"]; d.mkdir(exist_ok=True)
            n = len(post["slides"])
            for i, s in enumerate(post["slides"], 1):
                pg.set_content(slide_html(s, i, n, pathlib.Path(src).parent)); pg.wait_for_timeout(250)
                pg.screenshot(path=str(d / f"{i:02d}.jpg"), type="jpeg", quality=92)
            (d / "caption.txt").write_text(post["caption"])
        b.close()

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
