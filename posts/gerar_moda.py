"""Carrossel "Estudo de layout: moda e bem-estar" (post 21), no formato vitrine de telas.

A loja "sopro." é um estudo nosso (marca inventada). Fotos reais, em domínio público: ver moda/creditos.md.
Uso: python posts/gerar_moda.py
Saída: posts/moda/telas/*.png e posts/out/post-21-slide-01..07.jpg (1080x1350)
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

import gerar_posts as g
from gerar_wellness import ICO, brl

AQUI = Path(__file__).parent
FOTOS = AQUI / "moda" / "fotos"
TELAS = AQUI / "moda" / "telas"
HTML = AQUI / "moda" / "_html"
OUT = AQUI / "out"
TELAS.mkdir(parents=True, exist_ok=True)
POST, TOTAL = 21, 7

ICO = dict(ICO)
ICO["regua"] = '<rect x="2.5" y="8" width="19" height="8" rx="1.5"/><path d="M6.5 8v3M10 8v4M13.5 8v3M17 8v4"/>'
ICO["cabide"] = '<path d="M12 7.5a2 2 0 1 1 2-2c0 1.2-2 1.6-2 3l8.4 6.2a1.3 1.3 0 0 1-.8 2.3H4.4a1.3 1.3 0 0 1-.8-2.3L12 8.5"/>'


def f(n):
    return (FOTOS / f"{n}.jpg").as_uri()


def t(n):
    return (TELAS / f"{n}.png").as_uri()


def ic(n, s=22, cls="i"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" width="{s}" height="{s}">{ICO[n]}</svg>'


# nome, descrição, preço, foto, enquadramento da foto, nota, avaliações
PROD = [
    ("Top Raiz", "Suplex de toque macio", 129.90, "look-tapete", "object-position:72% 18%;transform:scale(1.25)", "4,8", 241),
    ("Legging Respiro", "Cintura alta, sem costura na frente", 189.90, "legging-costas", "object-position:62% 62%;transform:scale(1.2)", "4,9", 418),
    ("Tapete Eixo", "Antiderrapante · 4 mm", 159.90, "tapete-turquesa", "transform:scale(1.15)", "4,7", 132),
    ("Moletom Pausa", "Algodão felpado", 229.90, "moletom-rosa", "object-position:50% 92%", "4,8", 187),
]
LOOK = PROD[:3]
LOOK_SEP = sum(p[2] for p in LOOK)
LOOK_PRECO = 429.90
FRETE = 299

FONTES = '<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&family=Instrument+Serif:ital@0;1&display=block" rel="stylesheet">'

LOJA_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
:root{--cr:#F3F1ED;--st:#E7E2DA;--tx:#1C1B19;--mu:#6C685F;--ln:#DCD6CC;--br:#FFFFFF;--ac:#9C5A3C}
body{background:var(--cr);color:var(--tx);font:18px/1.45 'Instrument Sans',sans-serif;-webkit-font-smoothing:antialiased}
.s{font-family:'Instrument Serif',serif;font-weight:400;letter-spacing:-.01em}
.i{fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;flex:none}
img{display:block}
.top{background:var(--tx);color:#EDE9E2;text-align:center;font-size:15px;letter-spacing:.02em;padding:9px}
.hd{display:flex;align-items:center;justify-content:space-between;padding:20px 64px;border-bottom:1px solid var(--ln);background:var(--cr)}
.logo{font-size:34px;font-weight:700;letter-spacing:-.05em}.logo b{color:var(--ac)}
.hd nav{display:flex;gap:34px;font-size:17px;font-weight:500}
.hd .ics{display:flex;gap:22px;align-items:center}
.bag{position:relative}.bag b{position:absolute;top:-6px;right:-9px;background:var(--ac);color:#fff;font-size:11px;width:18px;height:18px;border-radius:50%;display:grid;place-items:center}
.eb{font-size:14px;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:var(--ac)}
.b1{display:inline-flex;align-items:center;justify-content:center;gap:10px;background:var(--tx);color:#F3F1ED;font-weight:600;border-radius:999px;padding:18px 34px}
.b2{display:inline-flex;align-items:center;border:1px solid var(--tx);border-radius:999px;padding:17px 30px;font-weight:600}
.est{display:inline-flex;gap:1px}.est .i{fill:#C08A4A;stroke:#C08A4A;stroke-width:1}
.verde{color:#3E6A45;font-weight:600}
.card{background:var(--br);border-radius:16px;overflow:hidden}
.fimg{background:#fff;overflow:hidden;position:relative}
.fimg img{width:100%;height:100%;object-fit:cover}
.mais{position:absolute;right:14px;bottom:14px;width:44px;height:44px;border-radius:50%;background:var(--tx);color:#fff;display:grid;place-items:center;font-size:26px;font-weight:300}
.pill{border:1px solid var(--ln);border-radius:999px;padding:9px 18px;font-weight:500;background:var(--br);display:inline-flex;align-items:center;justify-content:center}
.pill.on{border:2px solid var(--tx);padding:8px 17px}
.tam{display:flex;gap:8px}.tam span{min-width:52px;height:46px;border:1px solid var(--ln);border-radius:12px;display:grid;place-items:center;font-weight:600;background:var(--br);font-size:16px;position:relative}
.tam .on{border:2px solid var(--tx)}
.tam .pouco::after{content:"últimas";position:absolute;bottom:-20px;font-size:12px;font-weight:500;color:var(--ac)}
.ponto{position:absolute;width:40px;height:40px;border-radius:50%;background:rgba(255,255,255,.95);color:var(--tx);display:grid;place-items:center;font-weight:700;font-size:16px;box-shadow:0 0 0 8px rgba(255,255,255,.35)}
.cor{width:34px;height:34px;border-radius:50%;border:2px solid #fff;box-shadow:0 0 0 1px var(--ln)}
.cor.on{box-shadow:0 0 0 2px var(--tx)}
"""


def foto(p, h, extra=""):
    return f'<div class="fimg" style="height:{h}px;{extra}"><img src="{f(p[3])}" style="{p[4]}"></div>'


def card(p, h=380):
    n, sub, pr, img, enq, nota, qtd = p
    return f"""<div class="card"><div class="fimg" style="height:{h}px"><img src="{f(img)}" style="{enq}"><span class="mais">+</span></div>
<div style="padding:18px 20px 22px"><div style="font-weight:600;font-size:19px">{n}</div><div style="color:var(--mu);font-size:15px">{sub}</div>
<div style="display:flex;align-items:center;gap:6px;margin:8px 0 6px;font-size:14px;color:var(--mu)"><span class="est">{ic('estrela', 15)}</span>{nota} ({qtd})</div>
<div style="font-size:20px;font-weight:600">{brl(pr)}</div><div style="font-size:14px;color:var(--mu)">3x de {brl(pr / 3)} sem juros</div></div></div>"""


def cabecalho():
    return f"""<div class="top">Frete grátis acima de R$ {FRETE} · Primeira troca grátis em 30 dias · 5% off no Pix</div>
<header class="hd"><div class="logo">sopro<b>.</b></div><nav><span>Novidades</span><span>Yoga e pilates</span><span>Para ficar em casa</span><span>Camadas</span><span>Looks</span></nav>
<div class="ics">{ic('busca', 24)}{ic('conta', 24)}<span class="bag">{ic('sacola', 24)}<b>2</b></span></div></header>"""


def home():
    return f"""{cabecalho()}
<section style="display:grid;grid-template-columns:1fr 1.05fr;height:680px">
 <div style="padding:96px 64px 0">
  <p class="eb">Coleção Respiro</p>
  <h1 class="s" style="font-size:88px;line-height:.98;margin:22px 0 26px">Roupa que acompanha<br><em>o seu ritmo.</em></h1>
  <p style="font-size:21px;color:var(--mu);max-width:470px">Peças para treinar, desacelerar e ficar em casa, no mesmo armário.</p>
  <div style="display:flex;gap:14px;margin:36px 0 40px"><span class="b1">Comprar a coleção →</span><span class="b2">Ver os looks</span></div>
  <div style="display:flex;gap:28px;font-size:15px;color:var(--mu);flex-wrap:wrap">
   <span style="display:flex;gap:8px;align-items:center"><span class="est">{ic('estrela', 16)}</span>4,8 · 2.130 avaliações</span>
   <span style="display:flex;gap:8px;align-items:center">{ic('troca', 20)}Primeira troca grátis</span>
   <span style="display:flex;gap:8px;align-items:center">{ic('caminhao', 20)}Frete grátis acima de R$ {FRETE}</span></div>
 </div>
 <div style="position:relative;overflow:hidden"><img src="{f('look-tapete')}" style="width:100%;height:100%;object-fit:cover;object-position:68% 40%">
  <span class="ponto" style="left:52%;top:30%">1</span><span class="ponto" style="left:47%;top:74%">2</span><span class="ponto" style="left:17%;top:62%">3</span>
  <div style="position:absolute;right:30px;bottom:30px;display:flex;align-items:center;gap:14px;background:rgba(255,255,255,.95);border-radius:16px;padding:14px 18px;box-shadow:0 10px 30px rgba(30,30,20,.14)">
   <div><div style="font-weight:600;font-size:16px">Compre este look</div><div style="font-size:15px;color:var(--mu)">3 peças · {brl(LOOK_PRECO)}</div></div>
   <span style="width:40px;height:40px;border-radius:50%;background:var(--tx);color:#fff;display:grid;place-items:center;font-size:20px">→</span></div>
 </div>
</section>
<section style="padding:70px 64px 80px">
 <div style="display:flex;justify-content:space-between;align-items:end;margin-bottom:30px"><h2 class="s" style="font-size:52px">Mais vendidos</h2><span style="font-weight:600">Ver todos →</span></div>
 <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:22px">{''.join(card(p) for p in PROD)}</div>
</section>"""


def look():
    tams = [("P", "M", "G", "GG"), ("P", "M", "G", "GG"), None]
    escolha = ["P", "M", None]
    linhas = ""
    for k, p in enumerate(LOOK):
        if tams[k]:
            tt = "".join(f'<span class="{"on" if x == escolha[k] else ""}" style="min-width:42px;height:36px;font-size:14px">{x}</span>' for x in tams[k])
        else:
            tt = '<span style="color:var(--mu);font-size:14px">Tamanho único</span>'
        linhas += f"""<div style="display:flex;gap:14px;padding:16px 0;border-bottom:1px solid var(--ln)">
<span style="width:30px;height:30px;border-radius:50%;background:var(--tx);color:#fff;display:grid;place-items:center;font-weight:700;font-size:14px;flex:none;margin-top:14px">{k + 1}</span>
{foto(p, 74, 'width:64px;border-radius:10px;flex:none')}
<div style="flex:1"><div style="display:flex;justify-content:space-between"><b style="font-weight:600">{p[0]}</b><span style="font-weight:600">{brl(p[2])}</span></div>
<div class="tam" style="margin-top:8px;gap:6px">{tt}</div></div></div>"""
    cats = [("Yoga e pilates", "postura", "object-position:60% 50%"), ("Para ficar em casa", "trico-jeans", ""), ("Camadas", "casaco-costas", "object-position:50% 30%"), ("Tricô", "trico-cru", "")]
    tiles = "".join(f"""<div style="position:relative;height:300px;border-radius:16px;overflow:hidden"><img src="{f(n)}" style="width:100%;height:100%;object-fit:cover;{e}">
<span style="position:absolute;left:16px;bottom:16px;background:rgba(255,255,255,.95);border-radius:999px;padding:9px 18px;font-weight:600">{c} →</span></div>""" for c, n, e in cats)
    bens = [("caminhao", f"Frete grátis acima de R$ {FRETE}"), ("pix", "5% off no Pix"), ("troca", "Primeira troca grátis"), ("regua", "Guia de tamanho em cada peça")]
    bt = "".join(f'<div style="display:flex;align-items:center;gap:12px;justify-content:center;font-weight:500">{ic(i, 26)}{x}</div>' for i, x in bens)
    return f"""{cabecalho()}
<section style="padding:60px 64px 54px">
 <p class="eb">Compre o look</p>
 <h2 class="s" style="font-size:60px;margin:12px 0 8px">Look Respiro, com o tamanho de cada peça.</h2>
 <p style="font-size:20px;color:var(--mu)">Sem abrir três páginas. O desconto do look entra sozinho.</p>
 <div style="display:grid;grid-template-columns:1.25fr 1fr;gap:28px;margin-top:34px">
  <div style="position:relative;border-radius:18px;overflow:hidden;height:660px"><img src="{f('look-tapete')}" style="width:100%;height:100%;object-fit:cover;object-position:62% 40%">
   <span class="ponto" style="left:58%;top:30%">1</span><span class="ponto" style="left:52%;top:76%">2</span><span class="ponto" style="left:22%;top:63%">3</span></div>
  <aside style="background:var(--br);border-radius:18px;padding:26px 28px;display:flex;flex-direction:column">
   <div style="display:flex;justify-content:space-between;font-weight:600"><span>Neste look</span><span style="color:var(--mu);font-weight:500">3 peças</span></div>
   {linhas}
   <div style="display:flex;justify-content:space-between;color:var(--mu);margin-top:16px"><span>Peças separadas</span><s>{brl(LOOK_SEP)}</s></div>
   <div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:4px"><span style="font-weight:600">Look completo</span><span class="s" style="font-size:44px">{brl(LOOK_PRECO)}</span></div>
   <div style="display:flex;gap:10px;margin-top:8px;flex-wrap:wrap"><span style="background:#E4EDE2;color:#3E6A45;border-radius:999px;padding:6px 14px;font-weight:600;font-size:15px">Você economiza {brl(LOOK_SEP - LOOK_PRECO)}</span>
   <span style="background:#E4EDE2;color:#3E6A45;border-radius:999px;padding:6px 14px;font-weight:600;font-size:15px">Frete grátis</span></div>
   <span class="b1" style="margin-top:20px">Adicionar o look à sacola</span>
   <div style="text-align:center;font-size:15px;color:var(--mu);margin-top:12px">Não serviu? A primeira troca é grátis em 30 dias.</div>
  </aside>
 </div>
</section>
<section style="padding:0 64px 46px"><div style="display:grid;grid-template-columns:repeat(4,1fr);gap:16px">{tiles}</div></section>
<section style="padding:30px 64px 50px;border-top:1px solid var(--ln);display:grid;grid-template-columns:repeat(4,1fr)">{bt}</section>"""


def pdp():
    p = PROD[1]
    gal = [("legging-costas", "object-position:62% 62%;transform:scale(1.2)"), ("postura", "object-position:70% 50%"), ("look-tapete", "object-position:40% 95%"), ("casaco-costas", "")]
    thumbs = "".join(f'<div class="fimg" style="width:96px;height:120px;border-radius:12px;{"outline:2px solid var(--tx);outline-offset:2px" if k == 0 else ""}"><img src="{f(n)}" style="{e}"></div>' for k, (n, e) in enumerate(gal))
    acc = "".join(f'<div style="display:flex;justify-content:space-between;padding:16px 0;border-top:1px solid var(--ln);font-weight:600"><span>{x}</span><span style="font-weight:300;font-size:24px;line-height:1">+</span></div>' for x in ("Tecido e cuidados", "Medidas da peça", "Entrega e troca"))
    cores = "".join(f'<span class="cor{" on" if k == 0 else ""}" style="background:{c}"></span>' for k, c in enumerate(("#1F1F1F", "#CDBFA8", "#5E6B52", "#9C5A3C")))
    return f"""{cabecalho()}
<div style="padding:20px 64px;font-size:15px;color:var(--mu)">Início / Yoga e pilates / <span style="color:var(--tx)">Legging Respiro</span></div>
<section style="display:grid;grid-template-columns:1.1fr 1fr;gap:56px;padding:0 64px 64px">
 <div style="display:flex;gap:16px"><div style="display:grid;gap:12px;align-content:start">{thumbs}</div>
  <div class="fimg" style="flex:1;height:780px;border-radius:20px"><img src="{f('legging-costas')}" style="object-position:62% 62%;transform:scale(1.2)">
   <span style="position:absolute;left:20px;top:20px;background:var(--tx);color:#fff;border-radius:999px;padding:7px 15px;font-size:14px;font-weight:600">Mais vendida</span></div></div>
 <div style="padding-top:4px">
  <p class="eb">Legging</p>
  <h1 class="s" style="font-size:66px;line-height:1;margin:10px 0 12px">Respiro</h1>
  <div style="display:flex;align-items:center;gap:8px;color:var(--mu);font-size:16px"><span class="est">{''.join(ic('estrela', 17) for _ in range(5))}</span>{p[5]} · {p[6]} avaliações</div>
  <div style="font-size:38px;font-weight:600;margin-top:18px">{brl(p[2])}</div>
  <div style="color:var(--mu)">3x de {brl(p[2] / 3)} sem juros</div>
  <div class="verde" style="display:flex;gap:8px;align-items:center;margin-top:4px">{ic('pix', 18)}{brl(p[2] * .95)} no Pix (5% off)</div>
  <div style="margin:24px 0 10px;font-weight:600">Cor: <span style="font-weight:500;color:var(--mu)">Preto</span></div>
  <div style="display:flex;gap:12px">{cores}</div>
  <div style="display:flex;justify-content:space-between;margin:24px 0 10px"><b style="font-weight:600">Tamanho</b><span style="display:flex;gap:6px;align-items:center;text-decoration:underline">{ic('regua', 20)}Qual é o meu tamanho?</span></div>
  <div class="tam"><span>PP</span><span>P</span><span class="on">M</span><span class="pouco">G</span><span>GG</span></div>
  <div style="margin-top:34px;padding:16px 18px;border-radius:14px;background:var(--st);display:grid;gap:12px;font-size:16px">
   <div style="display:flex;gap:10px;align-items:center">{ic('cabide', 22)}A modelo tem 1,68 m e veste P.</div>
   <div><div style="display:flex;justify-content:space-between;font-size:14px;color:var(--mu)"><span>Justa</span><span>Caimento</span><span>Folgada</span></div>
   <div style="position:relative;height:6px;border-radius:9px;background:#fff;margin-top:6px"><i style="position:absolute;left:28%;top:-5px;width:16px;height:16px;border-radius:50%;background:var(--tx)"></i></div></div></div>
  <span class="b1" style="width:100%;margin-top:20px">{ic('sacola', 22)}Adicionar à sacola</span>
  <div style="display:flex;align-items:center;gap:12px;margin-top:14px;font-size:16px;color:var(--mu)">{ic('caminhao', 22)}Chega em 3 dias úteis · {ic('troca', 20)}Primeira troca grátis</div>
  <div style="display:flex;align-items:center;gap:14px;margin-top:18px;padding:14px;border:1px solid var(--ln);border-radius:14px;background:var(--br)">
   {foto(PROD[0], 64, 'width:64px;border-radius:10px')}
   <div style="flex:1"><div style="font-size:14px;color:var(--mu)">Complete o look</div><div style="font-weight:600">Top Raiz · {brl(PROD[0][2])}</div></div><span class="b2" style="padding:10px 18px">+ Adicionar</span></div>
  <div style="margin-top:20px">{acc}</div>
 </div>
</section>
<section style="padding:10px 64px 70px;border-top:1px solid var(--ln)">
 <h2 class="s" style="font-size:46px;margin:44px 0 26px">Complete o look</h2>
 <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:22px">{''.join(card(q, 340) for q in (PROD[0], PROD[2], PROD[3]))}
  <div class="card" style="display:flex;flex-direction:column;justify-content:center;padding:30px;background:var(--st)"><p class="eb">Look Respiro</p>
  <div class="s" style="font-size:40px;line-height:1.05;margin:12px 0 14px">As 3 peças por {brl(LOOK_PRECO)}</div><span class="b1" style="align-self:start;padding:14px 24px">Ver o look →</span></div></div>
</section>"""


MOB_CSS = """
.mh{display:flex;justify-content:space-between;align-items:center;padding:14px 18px;background:var(--cr);border-bottom:1px solid var(--ln)}
.mh .logo{font-size:28px}
.sticky{position:fixed;left:0;right:0;bottom:0;background:rgba(255,255,255,.97);border-top:1px solid var(--ln);padding:12px 16px 26px;display:flex;align-items:center;gap:12px;box-shadow:0 -8px 24px rgba(30,30,20,.08)}
"""


def barra():
    return f"""<div class="sticky"><span class="pill" style="padding:14px 16px;gap:8px;font-size:15px">Tam. <b>M</b> ▾</span>
<span class="b1" style="flex:1;padding:16px">Adicionar · R$ 189,90</span></div>"""


def mob_head():
    return f'<div class="top" style="font-size:12.5px;padding:7px">Primeira troca grátis em 30 dias</div><div class="mh">{ic("menu", 24)}<div class="logo">sopro<b>.</b></div><span class="bag">{ic("sacola", 24)}<b>1</b></span></div>'


def m1():
    cores = "".join(f'<span class="cor{" on" if k == 0 else ""}" style="background:{c};width:28px;height:28px"></span>' for k, c in enumerate(("#1F1F1F", "#CDBFA8", "#5E6B52", "#9C5A3C")))
    return f"""{mob_head()}
<div class="fimg" style="height:400px"><img src="{f('legging-costas')}" style="object-position:62% 62%;transform:scale(1.2)">
<span style="position:absolute;right:46px;top:14px;background:rgba(28,27,25,.8);color:#fff;border-radius:99px;padding:4px 11px;font-size:13px">1/6</span>
<span style="position:absolute;right:-30px;top:0;bottom:0;width:62px;border-radius:12px 0 0 12px;overflow:hidden"><img src="{f('postura')}" style="width:100%;height:100%;object-fit:cover;object-position:70% 50%"></span></div>
<div style="padding:16px 18px 120px">
 <div style="display:flex;justify-content:space-between;align-items:center"><h1 class="s" style="font-size:40px;line-height:1">Legging Respiro</h1></div>
 <div style="font-size:14px;color:var(--mu);display:flex;gap:5px;align-items:center;margin-top:6px"><span class="est">{ic('estrela', 15)}</span>4,9 (418)</div>
 <div style="font-size:27px;font-weight:600;margin-top:8px">R$ 189,90</div>
 <div style="font-size:15px;color:var(--mu)">3x de R$ 63,30 · <span class="verde">R$ 180,41 no Pix</span></div>
 <div style="display:flex;gap:10px;margin-top:14px">{cores}</div>
 <div style="display:flex;justify-content:space-between;margin:16px 0 8px;font-size:15px"><b style="font-weight:600">Tamanho</b><span style="text-decoration:underline">Qual é o meu?</span></div>
 <div class="tam" style="gap:6px"><span style="min-width:48px">PP</span><span style="min-width:48px">P</span><span class="on" style="min-width:48px">M</span><span class="pouco" style="min-width:48px">G</span><span style="min-width:48px">GG</span></div>
</div>{barra()}"""


def m2():
    tab = "".join(f'<div style="display:grid;grid-template-columns:1fr 1fr 1fr;padding:9px 0;border-top:1px solid var(--ln);{"font-weight:700" if a == "M" else "color:var(--mu)"}"><span>{a}</span><span>{b}</span><span>{c}</span></div>'
                  for a, b, c in (("P", "64–68", "92–96"), ("M", "68–72", "96–100"), ("G", "72–78", "100–106")))
    return f"""<div style="filter:blur(1.5px)">{m1()}</div>
<div style="position:fixed;inset:0;background:rgba(25,24,22,.45)"></div>
<div style="position:fixed;left:0;right:0;bottom:0;height:640px;background:var(--cr);border-radius:24px 24px 0 0;padding:12px 20px 26px;display:flex;flex-direction:column">
 <span style="width:44px;height:5px;border-radius:9px;background:var(--ln);align-self:center;margin-bottom:14px"></span>
 <div style="display:flex;justify-content:space-between;align-items:center"><h2 class="s" style="font-size:32px">Qual é o meu tamanho?</h2><span style="font-size:26px;font-weight:300">×</span></div>
 <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px">
  <div style="background:var(--br);border:1px solid var(--ln);border-radius:12px;padding:10px 14px"><div style="font-size:13px;color:var(--mu)">Altura</div><b style="font-weight:600">1,65 m</b></div>
  <div style="background:var(--br);border:1px solid var(--ln);border-radius:12px;padding:10px 14px"><div style="font-size:13px;color:var(--mu)">Peso</div><b style="font-weight:600">62 kg</b></div></div>
 <div style="font-size:14px;color:var(--mu);margin:14px 0 8px">Como você gosta de usar?</div>
 <div style="display:grid;grid-template-columns:repeat(3,1fr);background:var(--st);border-radius:12px;padding:4px;font-size:15px;text-align:center">
  <span style="padding:9px">Justa</span><span style="padding:9px;background:var(--br);border-radius:9px;font-weight:600">Na medida</span><span style="padding:9px">Folgada</span></div>
 <div style="margin-top:16px;background:var(--br);border:2px solid var(--tx);border-radius:14px;padding:14px 16px;display:flex;align-items:center;gap:14px">
  <span style="width:52px;height:52px;border-radius:50%;background:var(--tx);color:#fff;display:grid;place-items:center;font-size:22px;font-weight:700">M</span>
  <div><b style="font-weight:600">Recomendamos o M</b><div style="font-size:14px;color:var(--mu)">Para as suas medidas, na medida</div></div></div>
 <div style="margin-top:14px;font-size:14px"><div style="display:grid;grid-template-columns:1fr 1fr 1fr;color:var(--mu);padding-bottom:6px"><span>Tamanho</span><span>Cintura (cm)</span><span>Quadril (cm)</span></div>{tab}</div>
 <span class="b1" style="margin-top:auto;padding:16px">Escolher o M</span>
</div>"""


def m3():
    falta = FRETE - PROD[1][2]
    up = "".join(f"""<div style="display:flex;align-items:center;gap:12px;padding:11px 0;border-top:1px solid var(--ln)">
{foto(p, 54, 'width:54px;border-radius:10px;flex:none')}
<div style="flex:1"><div style="font-weight:600;font-size:15px">{p[0]}</div><div style="font-size:14px;color:var(--mu)">{brl(p[2])}</div></div>
<span style="border:1px solid var(--tx);border-radius:99px;padding:7px 13px;font-size:14px;font-weight:600">+ Adicionar</span></div>""" for p in (PROD[0], PROD[2]))
    return f"""<div style="filter:blur(1.5px)">{m1()}</div>
<div style="position:fixed;inset:0;background:rgba(25,24,22,.45)"></div>
<div style="position:fixed;top:0;bottom:0;right:0;width:352px;background:var(--cr);display:flex;flex-direction:column;box-shadow:-10px 0 30px rgba(0,0,0,.2)">
 <div style="display:flex;justify-content:space-between;align-items:center;padding:20px 18px 14px"><h2 class="s" style="font-size:32px">Sua sacola</h2><span style="font-size:26px;font-weight:300">×</span></div>
 <div style="margin:0 18px;padding:14px;border-radius:14px;background:var(--br)">
  <div style="font-size:14px">Faltam <b>{brl(falta)}</b> para o <b>frete grátis</b></div>
  <div style="height:8px;border-radius:9px;background:var(--st);margin-top:9px;overflow:hidden"><i style="display:block;height:100%;width:{PROD[1][2] / FRETE * 100:.0f}%;background:var(--tx)"></i></div></div>
 <div style="display:flex;gap:12px;align-items:center;padding:18px">
  {foto(PROD[1], 90, 'width:76px;border-radius:12px;flex:none')}
  <div style="flex:1"><div style="font-weight:600">Legging Respiro</div><div style="font-size:14px;color:var(--mu)">Preto · M</div><div style="display:flex;justify-content:space-between;margin-top:8px"><span class="pill" style="padding:3px 12px;font-size:14px">−&nbsp; 1 &nbsp;+</span><b style="font-weight:600">R$ 189,90</b></div></div></div>
 <div style="margin:0 18px;padding:14px 16px 6px;border-radius:14px;background:var(--br)">
  <div style="font-weight:600;font-size:15px">Complete o look</div><div style="font-size:13px;color:var(--mu);margin-bottom:6px">Com o top, o frete sai grátis</div>{up}</div>
 <div style="margin-top:auto;padding:16px 18px 28px;border-top:1px solid var(--ln);background:var(--br)">
  <div style="display:flex;justify-content:space-between;font-weight:600;margin-bottom:12px"><span>Subtotal</span><span>R$ 189,90</span></div>
  <span class="b1" style="width:100%;padding:16px">Finalizar compra</span>
  <div style="text-align:center;font-size:13px;color:var(--mu);margin-top:9px">Primeira troca grátis em 30 dias</div></div>
</div>"""


def doc(corpo, extra=""):
    return f'<!doctype html><html><head><meta charset="utf-8">{FONTES}<style>{LOJA_CSS}{extra}</style></head><body>{corpo}</body></html>'


SLIDE_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden}
body{font-family:'Inter Tight',sans-serif;-webkit-font-smoothing:antialiased;background:#FFFFFF;color:#0E0E10;padding:52px 56px 46px;display:flex;flex-direction:column;position:relative}
.brand{display:flex;align-items:center;gap:14px;font-size:27px}.brand b{font-weight:800}.brand span{opacity:.62}
header{display:flex;justify-content:space-between;align-items:center}
.count{font-size:24px;font-weight:600;opacity:.55}
footer{display:flex;justify-content:space-between;font-size:24px;font-weight:600;opacity:.6;margin-top:auto;padding-top:26px}
.cap{font-size:38px;line-height:1.12;font-weight:800;letter-spacing:-.035em;margin:34px 0 26px;text-wrap:balance}
.cap i{font-style:normal;display:inline-block;width:52px;height:52px;border-radius:50%;background:#0E0E10;color:#C6F432;font-size:26px;text-align:center;line-height:52px;margin-right:14px;vertical-align:4px}
.win{background:#fff;border:1px solid #E4E1DB;border-radius:18px;overflow:hidden;box-shadow:0 30px 70px rgba(50,45,35,.22);flex:none}
.wbar{height:34px;background:#F3F1ED;display:flex;gap:8px;align-items:center;padding:0 16px;border-bottom:1px solid #E1DDD5}
.wbar i{width:11px;height:11px;border-radius:50%;background:#D2CDC4}
.win .vista{overflow:hidden}.win .vista img{width:100%;display:block}
.fone{background:#0E0E10;border-radius:46px;padding:11px;box-shadow:0 30px 70px rgba(50,45,35,.28)}
.fone img{display:block;width:100%;border-radius:36px}
"""


def lamina(i, corpo, swipe=False, fundo=None, cor=None):
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;600;700;800&display=block" rel="stylesheet">
<style>{SLIDE_CSS}</style></head><body{f' style="background:{fundo};color:{cor}"' if fundo else ''}>
<header><div class="brand">{g.LOGO.format(arrow="#C6F432" if fundo else "#0E0E10")}<div><span>loading</span><b>convert</b></div></div><span class="count">{i}/{TOTAL}</span></header>
{corpo}
<footer><span>@loadingconvert</span><span>{"arraste →" if swipe else "CRO para e-commerce"}</span></footer></body></html>"""


def janela(tela, altura):
    return f'<div class="win"><div class="wbar"><i></i><i></i><i></i></div><div class="vista" style="height:{altura}px"><img src="{t(tela)}"></div></div>'


def slides():
    capa = f"""<p style="margin-top:58px;font-size:24px;font-weight:700;letter-spacing:.12em;opacity:.55">ESTUDO DE LAYOUT · MODA E BEM-ESTAR</p>
<h1 style="font-size:76px;line-height:1.02;letter-spacing:-.05em;font-weight:800;margin-top:18px;max-width:920px">Do look na foto para a sacola, <span style="background:#C6F432;padding:0 12px;border-radius:8px">em um toque.</span></h1>
<div style="position:absolute;left:70px;top:520px;width:840px;transform:perspective(2600px) rotateY(-14deg) rotateX(8deg) rotateZ(-5deg);transform-origin:left center">
 <div style="background:#18181A;border-radius:22px 22px 6px 6px;padding:16px 16px 22px;box-shadow:0 40px 80px rgba(50,45,35,.3)">
  <div style="height:470px;overflow:hidden;border-radius:6px"><img src="{t('home')}" style="width:100%;display:block"></div></div>
 <div style="height:22px;margin:0 -46px;background:linear-gradient(#D9D6D0,#A9A59D);border-radius:2px 2px 18px 18px"></div></div>
<div class="fone" style="position:absolute;right:56px;top:640px;width:284px;transform:rotate(4deg)"><img src="{t('m1')}"></div>"""
    s2 = f'<p class="cap"><i>1</i>Coleção, nota e troca grátis já na primeira dobra</p>{janela("home", 990)}'
    s3 = f'<p class="cap"><i>2</i>O look inteiro na sacola, com o tamanho de cada peça</p>{janela("look", 990)}'
    s4 = f'<p class="cap"><i>3</i>Caimento e altura da modelo antes de comprar</p>{janela("pdp", 990)}'
    s5 = f"""<p class="cap"><i>4</i>No celular, um provador rápido indica o tamanho</p>
<div style="display:flex;gap:34px;justify-content:center;margin-top:4px"><div class="fone" style="width:462px"><img src="{t('m1')}"></div><div class="fone" style="width:462px"><img src="{t('m2')}"></div></div>"""
    s6 = f"""<p class="cap"><i>5</i>Sacola que mostra quanto falta para o frete grátis</p>
<div style="display:flex;gap:40px;align-items:center;justify-content:center">
 <div class="fone" style="width:486px;flex:none"><img src="{t('m3')}"></div>
 <ul style="list-style:none;display:grid;gap:30px;font-size:30px;line-height:1.25;font-weight:600;width:390px">
  <li><b style="display:block;font-size:22px;letter-spacing:.08em;opacity:.5;margin-bottom:6px">BARRA DE PROGRESSO</b>A cliente vê quanto falta para não pagar frete.</li>
  <li><b style="display:block;font-size:22px;letter-spacing:.08em;opacity:.5;margin-bottom:6px">COMPLETE O LOOK</b>Com o top sugerido, o pedido passa do valor do frete grátis.</li></ul></div>"""
    fim = f"""<div style="margin:auto 0;padding-top:40px">
<p style="font-size:26px;font-weight:700;letter-spacing:.12em;color:#C6F432">PARA MARCAS DE MODA</p>
<h2 style="font-size:84px;line-height:1.02;letter-spacing:-.05em;font-weight:800;margin-top:22px">Quer uma loja assim para a sua marca?</h2>
<p style="font-size:36px;line-height:1.35;opacity:.7;margin-top:34px;max-width:860px">A gente começa pelo diagnóstico grátis: mostra o que trava as vendas da sua página hoje.</p>
<span style="display:inline-flex;margin-top:52px;padding:26px 44px;border-radius:999px;background:#C6F432;color:#0E0E10;font-size:36px;font-weight:800">Mande AUDITORIA no direct →</span></div>"""
    return [lamina(1, capa, True), lamina(2, s2, True), lamina(3, s3, True), lamina(4, s4, True), lamina(5, s5, True), lamina(6, s6, True),
            lamina(7, fim, fundo="#0E0E10", cor="#F5F3EE")]


def abrir(pg, nome, html):
    # as páginas viram arquivos no disco para poderem carregar as fotos locais
    HTML.mkdir(exist_ok=True)
    arq = HTML / f"{nome}.html"
    arq.write_text(html, encoding="utf-8")
    pg.goto(arq.as_uri(), wait_until="networkidle")
    pg.evaluate("document.fonts.ready")
    pg.evaluate("Promise.all([...document.images].map(i=>i.complete?1:new Promise(r=>{i.onload=i.onerror=r})))")
    falhas = pg.evaluate("[...document.images].filter(i=>!i.naturalWidth).map(i=>i.src.slice(-40))")
    assert not falhas, (nome, falhas)
    if nome.startswith("lamina"):
        fim = pg.evaluate("Math.round(document.querySelector('footer').getBoundingClientRect().bottom)")
        assert fim <= 1310, (nome, "rodapé fora da lâmina", fim)


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        for nome, html, w, h, dsf in (("home", doc(home()), 1440, 1500, 1.5), ("look", doc(look()), 1440, 1500, 1.5), ("pdp", doc(pdp()), 1440, 1500, 1.5),
                                      ("m1", doc(m1(), MOB_CSS), 390, 844, 3), ("m2", doc(m2(), MOB_CSS), 390, 844, 3), ("m3", doc(m3(), MOB_CSS), 390, 844, 3)):
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=dsf)
            abrir(pg, nome, html)
            pg.wait_for_timeout(300)
            pg.screenshot(path=str(TELAS / f"{nome}.png"), full_page=w > 400)
            pg.close()
            print("tela", nome)
        for k, html in enumerate(slides(), 1):
            pg = b.new_page(viewport={"width": 1080, "height": 1350})
            abrir(pg, f"lamina{k}", html)
            pg.wait_for_timeout(200)
            pg.screenshot(path=str(OUT / f"post-{POST}-slide-{k:02d}.jpg"), type="jpeg", quality=92)
            pg.close()
            print("lâmina", k)
        b.close()


if __name__ == "__main__":
    main()
