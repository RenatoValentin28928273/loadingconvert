"""Gera as telas do "Estudo de redesign" da LP a partir do carrossel (posts/gerar_antes_depois.py).

Uso: python scripts/gerar_telas_lp.py  →  img/olmeira-atual.webp e img/olmeira-proposta.webp
"""
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "posts"))
from gerar_antes_depois import ATUAL, CSS, PROPOSTA  # noqa: E402

OUT = RAIZ / "img"
OUT.mkdir(exist_ok=True)
W, H = 412, 944


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        for nome, corpo in (("atual", ATUAL), ("proposta", PROPOSTA)):
            pg.set_content(f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;600;700;800&display=block" rel="stylesheet">
<style>{CSS}
html,body{{width:{W}px;height:{H}px;background:#fff}}
#t{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:#fff;color:#17181A}}</style></head><body><div id="t">{corpo}</div></body></html>""", wait_until="networkidle")
            pg.evaluate("document.fonts.ready")
            img = Image.open(BytesIO(pg.screenshot(type="png")))
            alvo = OUT / f"olmeira-{nome}.webp"
            img.convert("RGB").save(alvo, "WEBP", quality=86, method=6)
            print(alvo.name, img.size, alvo.stat().st_size // 1024, "KB")
        b.close()


if __name__ == "__main__":
    main()
