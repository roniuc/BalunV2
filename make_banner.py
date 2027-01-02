"""Перегенерировать баннер: python make_banner.py (нужен Playwright, только для разработки)."""
from playwright.sync_api import sync_playwright
import config

logo = (config.ROOT / "webapp" / "logo.svg").read_text(encoding="utf-8")
clouds = "".join(f'<i style="left:{x}px;top:{y}px;transform:scale({s})"></i>' for x, y, s in
                 [(60, 40, 1), (520, 380, 1.5), (980, 50, .8), (1080, 400, 1.1), (-40, 390, 1.2), (560, 60, .6)])
balloons = "".join(f'<b style="left:{x}px;top:{y}px;width:{w}px;height:{w * 1.18:.0f}px;background:{c};--c:{c}"></b>' for x, y, w, c in
                   [(720, 250, 92, "#2fb48a"), (1040, 170, 112, "#f79e2f"), (690, 70, 72, "#4a8fe7"), (1110, 40, 58, "#7b61ff")])
html = f"""<meta charset="utf-8"><style>body{{margin:0;width:1200px;height:500px;overflow:hidden;position:relative;color:#231f45;font-family:Inter,system-ui,sans-serif;background:linear-gradient(#bfe4ff,#fff7ee 85%)}}
i,b{{position:absolute;display:block}}
i{{width:150px;height:46px;border-radius:40px;background:#ffffffc0}}i:before{{content:"";position:absolute;width:70px;height:70px;border-radius:50%;background:inherit;left:32px;top:-32px}}
b{{border-radius:50%;box-shadow:inset -14px -14px 0 #0000001a}}b:before{{content:"";position:absolute;left:20%;top:14%;width:18%;height:26%;border-radius:50%;background:#ffffff70;transform:rotate(35deg)}}
b:after{{content:"";position:absolute;left:50%;top:99%;width:2px;height:90px;background:#231f4540}}
div{{position:absolute;left:76px;top:122px;font-size:34px;font-weight:600;color:#ff6b57}}h1{{color:#231f45;font-size:90px;margin:14px 0;letter-spacing:-3px}}span{{color:#5d5880}}
svg{{position:absolute;left:800px;top:70px;width:300px;height:360px;transform:rotate(7deg);filter:drop-shadow(0 24px 30px #231f4533)}}</style>
{clouds}{balloons}<div>Цифровой магазин<h1>{config.SHOP_NAME}</h1><span>Игры, подписки и нейросети</span></div>{logo}"""
with sync_playwright() as p:
    br = p.chromium.launch()
    page = br.new_page(viewport={"width": 1200, "height": 500})
    for name, text in (("banner.png", html), ("banner_en.png", html.replace("Цифровой магазин", "Digital store")
                                                 .replace("Игры, подписки и нейросети", "Games, subscriptions and AI")
                                                 .replace("Игры и нейросети", "Games and AI"))):
        page.set_content(text)
        page.screenshot(path=str(config.ROOT / "assets" / name))
    br.close()
