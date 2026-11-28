"""Carrossel "Estudo de layout: loja de bem-estar" (post 20), no formato vitrine de telas.

A loja "tília" é um estudo nosso (marca inventada). Fotos reais, em domínio público: ver wellness/creditos.md.
Uso: python posts/gerar_wellness.py
Saída: posts/wellness/telas/*.png e posts/out/post-20-slide-01..07.jpg (1080x1350)
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

import gerar_posts as g

AQUI = Path(__file__).parent
FOTOS = AQUI / "wellness" / "fotos"
TELAS = AQUI / "wellness" / "telas"
OUT = AQUI / "out"
TELAS.mkdir(parents=True, exist_ok=True)
POST, TOTAL = 20, 7


def f(n):
    return (FOTOS / f"{n}.jpg").as_uri()


def t(n):
    return (TELAS / f"{n}.png").as_uri()


def brl(v):
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


ICO = {
    "busca": '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
    "conta": '<circle cx="12" cy="8.5" r="3.8"/><path d="M4.5 20c1.2-3.9 4.1-5.6 7.5-5.6s6.3 1.7 7.5 5.6"/>',
    "sacola": '<path d="M5 8.5h14l-1.1 11.2a1.5 1.5 0 0 1-1.5 1.3H7.6a1.5 1.5 0 0 1-1.5-1.3z"/><path d="M8.8 8.5V7a3.2 3.2 0 0 1 6.4 0v1.5"/>',
    "estrela": '<path d="M12 3.6l2.5 5.2 5.7.8-4.1 4 1 5.6-5.1-2.7-5.1 2.7 1-5.6-4.1-4 5.7-.8z"/>',
    "caminhao": '<path d="M2.5 6.5h11v9.5h-11zM13.5 9.5h4.2l3.3 3.4v3.1h-7.5"/><circle cx="6.5" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/>',
    "troca": '<path d="M8.5 4.5L4.5 8.5l4 4M4.5 8.5h10a5 5 0 0 1 0 10H8"/>',
    "cadeado": '<rect x="5" y="10.5" width="14" height="10" rx="2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>',
    "conversa": '<path d="M4.5 18.5l1.3-3.6A7.5 7.5 0 1 1 9 18z"/>',
    "folha": '<path d="M5 19c0-8 5-13.5 14-14-.4 9-6 14-14 14z"/><path d="M5 19l7-7"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "pix": '<path d="M12 3.5l8.5 8.5-8.5 8.5L3.5 12z"/><path d="M8.5 12h7"/>',
    "check": '<path d="M5.5 12.5l4 4 9-9"/>',
    "gota": '<path d="M12 3.5c3.4 4.4 6 7.7 6 10.7a6 6 0 0 1-12 0c0-3 2.6-6.3 6-10.7z"/>',
    "banho": '<path d="M3.5 12h17v2.5a5 5 0 0 1-5 5h-7a5 5 0 0 1-5-5zM6.5 12V6.2a2.2 2.2 0 0 1 4.2-1"/>',
    "respira": '<path d="M3.5 9.5h11a3 3 0 1 0-3-3M3.5 14.5h15a3 3 0 1 1-3 3"/>',
}


def ic(n, s=22, cls="i"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" width="{s}" height="{s}">{ICO[n]}</svg>'


PROD = [
    ("Óleo essencial de lavanda", "10 ml · 100% puro", 69.90, "oleo-frasco", "4,9", 312, True),
    ("Chá Pausa", "Blend de ervas · 60 g", 39.90, "cha-xicara", "4,8", 208, False),
    ("Kit Banho Sereno", "Sais e bomba de banho", 89.90, "banho-kit", "4,8", 164, False),
    ("Sabonete de alecrim", "Barra vegetal · 120 g", 29.90, "sabonete", "4,7", 97, False),
]
RITUAL_SEP = sum(p[2] for p in PROD)
RITUAL = 199.90

FONTES = '<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300..600;1,9..144,300..500&family=Inter:wght@400;500;600;700&display=block" rel="stylesheet">'

LOJA_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
:root{--cr:#F4EFE7;--ar:#EAE2D5;--vd:#2E3B30;--sv:#7C8B6B;--tx:#262622;--mu:#6E6A60;--ln:#DED5C7;--br:#FFFDF9}
body{background:var(--cr);color:var(--tx);font:18px/1.45 Inter,sans-serif;-webkit-font-smoothing:antialiased}
.s{font-family:Fraunces,serif;font-weight:400;letter-spacing:-.01em}
.i{fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;flex:none}
img{display:block}
.top{background:var(--vd);color:#EDE6D8;text-align:center;font-size:15px;letter-spacing:.02em;padding:9px}
.hd{display:flex;align-items:center;justify-content:space-between;padding:22px 64px;border-bottom:1px solid var(--ln);background:var(--cr)}
.logo{display:flex;align-items:center;gap:8px;font-family:Fraunces,serif;font-size:34px;color:var(--vd);letter-spacing:-.02em}
.logo .i{color:var(--sv);stroke-width:1.6}
.hd nav{display:flex;gap:34px;font-size:17px;font-weight:500}
.hd .ics{display:flex;gap:22px;align-items:center}
.bag{position:relative}.bag b{position:absolute;top:-6px;right:-9px;background:var(--vd);color:#fff;font-size:11px;width:18px;height:18px;border-radius:50%;display:grid;place-items:center}
.eb{font-size:14px;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:var(--sv)}
.b1{display:inline-flex;align-items:center;justify-content:center;gap:10px;background:var(--vd);color:#F4EFE7;font-weight:600;border-radius:999px;padding:18px 34px}
.b2{display:inline-flex;align-items:center;border:1px solid var(--tx);border-radius:999px;padding:17px 30px;font-weight:600}
.est{color:#B98A3E;display:inline-flex;gap:1px}.est .i{fill:#C99A4B;stroke:#C99A4B;stroke-width:1}
.verde{color:#3F6B43;font-weight:600}
.card{background:var(--br);border-radius:18px;overflow:hidden}
.fimg{background:#fff;overflow:hidden;position:relative}
.fimg img{width:100%;height:100%;object-fit:cover}
.mais{position:absolute;right:14px;bottom:14px;width:44px;height:44px;border-radius:50%;background:var(--vd);color:#fff;display:grid;place-items:center;font-size:26px;font-weight:300}
.pill{border:1px solid var(--ln);border-radius:999px;padding:9px 18px;font-weight:500;background:var(--br)}
.pill.on{border:2px solid var(--vd);padding:8px 17px}
"""


def card(p, h=360):
    n, sub, pr, img, nota, qtd, branco = p
    return f"""<div class="card"><div class="fimg" style="height:{h}px">
<img src="{f(img)}" style="{'transform:scale(1.55)' if branco else ''}"><span class="mais">+</span></div>
<div style="padding:18px 20px 22px"><div style="font-weight:600;font-size:19px">{n}</div><div style="color:var(--mu);font-size:15px">{sub}</div>
<div style="display:flex;align-items:center;gap:6px;margin:8px 0 6px;font-size:14px;color:var(--mu)"><span class="est">{ic('estrela',15)}</span>{nota} ({qtd})</div>
<div style="font-size:20px;font-weight:600">{brl(pr)}</div><div style="font-size:14px;color:var(--mu)">3x de {brl(pr / 3)} sem juros</div></div></div>"""


def cabecalho():
    return f"""<div class="top">Frete grátis acima de R$ 199 · Envio em até 24 h úteis · 5% off no Pix</div>
<header class="hd"><div class="logo">{ic('folha', 26)}tília</div><nav><span>Rituais</span><span>Óleos</span><span>Chás</span><span>Banho</span><span>Presentes</span></nav>
<div class="ics">{ic('busca', 24)}{ic('conta', 24)}<span class="bag">{ic('sacola', 24)}<b>2</b></span></div></header>"""


def home():
    return f"""{cabecalho()}
<section style="display:grid;grid-template-columns:1fr 1fr;height:660px">
 <div style="padding:92px 72px 0 64px">
  <p class="eb">Ritual da noite</p>
  <h1 class="s" style="font-size:80px;line-height:1.02;margin:22px 0 26px;color:var(--vd)">Desacelere<br><em style="font-weight:300">antes de dormir.</em></h1>
  <p style="font-size:21px;color:var(--mu);max-width:470px">Óleo, chá e banho escolhidos para fechar o dia com calma.</p>
  <div style="display:flex;gap:14px;margin:36px 0 40px"><span class="b1">Montar meu ritual →</span><span class="b2">Ver mais vendidos</span></div>
  <div style="display:flex;gap:28px;font-size:15px;color:var(--mu);flex-wrap:wrap">
   <span style="display:flex;gap:8px;align-items:center"><span class="est">{ic('estrela', 16)}</span>4,8 · 1.240 avaliações</span>
   <span style="display:flex;gap:8px;align-items:center">{ic('caminhao', 20)}Frete grátis acima de R$ 199</span>
   <span style="display:flex;gap:8px;align-items:center">{ic('troca', 20)}Troca em 30 dias</span></div>
 </div>
 <div style="position:relative;overflow:hidden"><img src="{f('toalhas-alecrim')}" style="width:100%;height:100%;object-fit:cover;object-position:50% 40%">
  <div style="position:absolute;left:36px;bottom:36px;display:flex;align-items:center;gap:14px;background:rgba(255,253,249,.94);border-radius:16px;padding:12px 16px 12px 12px;box-shadow:0 10px 30px rgba(40,40,20,.12)">
   <div class="fimg" style="width:62px;height:62px;border-radius:10px"><img src="{f('oleo-frasco')}" style="transform:scale(2.2)"></div>
   <div><div style="font-weight:600;font-size:16px">Óleo de lavanda</div><div style="font-size:15px;color:var(--mu)">R$ 69,90 · 4,9 ★</div></div>
   <span style="margin-left:10px;width:38px;height:38px;border-radius:50%;background:var(--vd);color:#fff;display:grid;place-items:center;font-size:22px">+</span></div>
 </div>
</section>
<section style="padding:70px 64px 80px">
 <div style="display:flex;justify-content:space-between;align-items:end;margin-bottom:30px"><h2 class="s" style="font-size:46px;color:var(--vd)">Mais vendidos</h2><span style="font-weight:600">Ver todos →</span></div>
 <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:22px">{''.join(card(p) for p in PROD)}</div>
</section>"""


def ritual():
    linhas = "".join(f"""<div style="display:flex;align-items:center;gap:14px;padding:14px 0;border-bottom:1px solid var(--ln)">
<span style="width:26px;height:26px;border-radius:7px;background:var(--vd);color:#fff;display:grid;place-items:center">{ic('check', 17)}</span>
<div class="fimg" style="width:58px;height:58px;border-radius:10px"><img src="{f(p[3])}" style="{'transform:scale(2.2)' if p[6] else ''}"></div>
<div style="flex:1"><div style="font-weight:600;font-size:17px">{p[0]}</div><div style="font-size:14px;color:var(--mu)">{p[1]}</div></div>
<div style="font-weight:600">{brl(p[2])}</div></div>""" for p in PROD)
    lifestyle = ["oleos-flores", "cha-dois-copos", "banho-kit", "sabonete"]
    fotos = "".join(f"""<div style="position:relative;border-radius:16px;overflow:hidden"><img src="{f(n)}" style="width:100%;height:100%;object-fit:cover">
<span style="position:absolute;left:14px;top:14px;width:34px;height:34px;border-radius:50%;background:rgba(255,253,249,.95);color:var(--vd);display:grid;place-items:center;font-weight:700">{k + 1}</span></div>""" for k, n in enumerate(lifestyle))
    cats = [("Óleos", "oleo-trio"), ("Chás", "cha-xicara"), ("Banho", "maos-spa"), ("Presentes", "frascos-ervas")]
    tiles = "".join(f"""<div style="position:relative;height:300px;border-radius:16px;overflow:hidden"><img src="{f(n)}" style="width:100%;height:100%;object-fit:cover;{'transform:scale(1.5)' if n == 'oleo-trio' else ''}">
<span style="position:absolute;left:16px;bottom:16px;background:rgba(255,253,249,.95);border-radius:999px;padding:9px 18px;font-weight:600">{c} →</span></div>""" for c, n in cats)
    bens = [("caminhao", "Frete grátis acima de R$ 199"), ("pix", "5% off no Pix"), ("troca", "Troca em 30 dias"), ("conversa", "Atendimento no WhatsApp")]
    bt = "".join(f'<div style="display:flex;align-items:center;gap:12px;justify-content:center;color:var(--vd);font-weight:500">{ic(i, 26)}{x}</div>' for i, x in bens)
    return f"""{cabecalho()}
<section style="padding:64px 64px 56px">
 <p class="eb">Monte seu ritual</p>
 <h2 class="s" style="font-size:56px;color:var(--vd);margin:14px 0 10px">Ritual da noite, em quatro passos.</h2>
 <p style="font-size:20px;color:var(--mu)">Escolha o que faz sentido para você. O desconto do kit entra sozinho.</p>
 <div style="display:grid;grid-template-columns:1.35fr 1fr;gap:28px;margin-top:36px">
  <div style="display:grid;grid-template-columns:1fr 1fr;grid-template-rows:300px 300px;gap:14px">{fotos}</div>
  <aside style="background:var(--br);border-radius:18px;padding:28px 30px;display:flex;flex-direction:column">
   <div style="display:flex;justify-content:space-between;font-weight:600"><span>Neste ritual</span><span style="color:var(--mu);font-weight:500">4 itens</span></div>
   {linhas}
   <div style="display:flex;justify-content:space-between;color:var(--mu);margin-top:18px"><span>Itens separados</span><s>{brl(RITUAL_SEP)}</s></div>
   <div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:6px"><span style="font-weight:600">Ritual completo</span><span class="s" style="font-size:40px;color:var(--vd)">{brl(RITUAL)}</span></div>
   <div style="display:flex;gap:10px;margin-top:10px;flex-wrap:wrap"><span style="background:#E3ECDD;color:#3F6B43;border-radius:999px;padding:6px 14px;font-weight:600;font-size:15px">Você economiza {brl(RITUAL_SEP - RITUAL)}</span>
   <span style="background:#E3ECDD;color:#3F6B43;border-radius:999px;padding:6px 14px;font-weight:600;font-size:15px">Frete grátis incluso</span></div>
   <span class="b1" style="margin-top:22px">Adicionar o ritual à sacola</span>
   <div style="text-align:center;font-size:15px;color:var(--mu);margin-top:12px">ou {brl(RITUAL * .95)} no Pix · 3x de {brl(RITUAL / 3)}</div>
  </aside>
 </div>
</section>
<section style="padding:0 64px 46px"><div style="display:grid;grid-template-columns:repeat(4,1fr);gap:16px">{tiles}</div></section>
<section style="padding:30px 64px 50px;border-top:1px solid var(--ln);display:grid;grid-template-columns:repeat(4,1fr)">{bt}</section>"""


def pdp():
    p = PROD[0]
    thumbs = "".join(f'<div class="fimg" style="width:96px;height:110px;border-radius:12px;{"outline:2px solid var(--vd);outline-offset:2px" if k == 0 else ""}"><img src="{f(n)}" style="{"transform:scale(1.9)" if n == "oleo-frasco" else ("transform:scale(1.4)" if n == "oleo-trio" else "")}"></div>'
                     for k, n in enumerate(["oleo-frasco", "oleo-trio", "frascos-ervas", "maos-spa", "oleos-flores"]))
    acc = "".join(f'<div style="display:flex;justify-content:space-between;padding:17px 0;border-top:1px solid var(--ln);font-weight:600"><span>{x}</span><span style="font-weight:300;font-size:24px;line-height:1">+</span></div>' for x in ("Como usar", "Composição", "Entrega e troca"))
    return f"""{cabecalho()}
<div style="padding:22px 64px;font-size:15px;color:var(--mu)">Início / Óleos / <span style="color:var(--tx)">Lavanda</span></div>
<section style="display:grid;grid-template-columns:1.12fr 1fr;gap:56px;padding:0 64px 64px">
 <div style="display:flex;gap:16px"><div style="display:grid;gap:12px;align-content:start">{thumbs}</div>
  <div class="fimg" style="flex:1;height:740px;border-radius:20px"><img src="{f('oleo-frasco')}" style="transform:scale(2.05);object-position:50% 46%">
   <span style="position:absolute;left:20px;top:20px;background:var(--vd);color:#fff;border-radius:999px;padding:7px 15px;font-size:14px;font-weight:600">Mais vendido</span></div></div>
 <div style="padding-top:6px">
  <p class="eb">Óleo essencial</p>
  <h1 class="s" style="font-size:60px;color:var(--vd);margin:8px 0 10px">Lavanda</h1>
  <div style="display:flex;align-items:center;gap:8px;color:var(--mu);font-size:16px"><span class="est">{''.join(ic('estrela', 17) for _ in range(5))}</span>4,9 · 312 avaliações</div>
  <p style="color:var(--mu);margin:18px 0 22px;max-width:520px">Aroma floral e suave, para o difusor, o banho ou a massagem. {p[1]}.</p>
  <div style="font-size:38px;font-weight:600">{brl(p[2])}</div>
  <div style="color:var(--mu)">3x de {brl(p[2] / 3)} sem juros</div>
  <div class="verde" style="display:flex;gap:8px;align-items:center;margin-top:4px">{ic('pix', 18)}{brl(p[2] * .95)} no Pix (5% off)</div>
  <div style="margin:26px 0 12px;font-weight:600">Tamanho</div>
  <div style="display:flex;gap:10px"><span class="pill on">10 ml</span><span class="pill">30 ml · R$ 149,90</span></div>
  <div style="display:grid;gap:10px;margin:24px 0">
   <div style="display:flex;align-items:center;gap:12px;border:2px solid var(--vd);border-radius:14px;padding:14px 16px;background:var(--br)"><span style="width:20px;height:20px;border-radius:50%;border:6px solid var(--vd)"></span><b style="font-weight:600;flex:1">Compra única</b>{brl(p[2])}</div>
   <div style="display:flex;align-items:center;gap:12px;border:1px solid var(--ln);border-radius:14px;padding:15px 17px"><span style="width:20px;height:20px;border-radius:50%;border:1.5px solid var(--mu)"></span><span style="flex:1">Assinar a cada 60 dias <span class="verde">· −10%</span></span>{brl(p[2] * .9)}</div></div>
  <div style="display:flex;gap:12px"><span class="pill" style="display:flex;gap:22px;padding:17px 22px;font-size:18px">−<b>1</b>+</span><span class="b1" style="flex:1">{ic('sacola', 22)}Adicionar à sacola</span></div>
  <div style="display:flex;align-items:center;gap:12px;margin-top:16px;padding:14px 16px;border-radius:14px;background:var(--ar);font-size:16px">{ic('caminhao', 24)}<span>CEP 01310-100 · <b style="font-weight:600">chega em 3 dias úteis</b></span><span style="margin-left:auto;text-decoration:underline">alterar</span></div>
  <div style="display:flex;align-items:center;gap:14px;margin-top:18px;padding:14px;border:1px solid var(--ln);border-radius:14px;background:var(--br)">
   <div class="fimg" style="width:64px;height:64px;border-radius:10px"><img src="{f('cha-xicara')}"></div>
   <div style="flex:1"><div style="font-size:14px;color:var(--mu)">Combina com</div><div style="font-weight:600">Chá Pausa · R$ 39,90</div></div><span class="b2" style="padding:10px 18px">+ Adicionar</span></div>
  <div style="margin-top:22px">{acc}</div>
 </div>
</section>"""


MOB_CSS = """
.mh{display:flex;justify-content:space-between;align-items:center;padding:14px 18px;background:var(--cr);border-bottom:1px solid var(--ln)}
.mh .logo{font-size:28px}
.sticky{position:fixed;left:0;right:0;bottom:0;background:rgba(255,253,249,.97);border-top:1px solid var(--ln);padding:12px 16px 26px;display:flex;align-items:center;gap:14px;box-shadow:0 -8px 24px rgba(40,40,20,.08)}
"""


def barra():
    return f"""<div class="sticky"><div><div style="font-weight:700;font-size:19px">R$ 69,90</div><div style="font-size:13px;color:var(--mu)">ou R$ 66,41 no Pix</div></div>
<span class="b1" style="flex:1;padding:16px">{ic('sacola', 20)}Adicionar à sacola</span></div>"""


def mob_head():
    return f'<div class="top" style="font-size:12.5px;padding:7px">Frete grátis acima de R$ 199</div><div class="mh">{ic("menu", 24)}<div class="logo">{ic("folha", 22)}tília</div><span class="bag">{ic("sacola", 24)}<b>1</b></span></div>'


def m1():
    return f"""{mob_head()}
<div class="fimg" style="height:390px"><img src="{f('oleo-frasco')}" style="transform:scale(2.3);object-position:50% 46%">
<span style="position:absolute;right:46px;top:14px;background:rgba(46,59,48,.85);color:#fff;border-radius:99px;padding:4px 11px;font-size:13px">1/5</span>
<span style="position:absolute;right:-30px;top:0;bottom:0;width:62px;border-radius:12px 0 0 12px;overflow:hidden"><img src="{f('oleo-trio')}" style="width:100%;height:100%;object-fit:cover"></span></div>
<div style="padding:18px 18px 120px">
 <p class="eb" style="font-size:12px">Óleo essencial</p>
 <div style="display:flex;justify-content:space-between;align-items:center"><h1 class="s" style="font-size:38px;color:var(--vd)">Lavanda</h1><span style="font-size:14px;color:var(--mu);display:flex;gap:5px;align-items:center"><span class="est">{ic('estrela', 15)}</span>4,9 (312)</span></div>
 <div style="font-size:28px;font-weight:600;margin-top:6px">R$ 69,90</div>
 <div style="font-size:15px;color:var(--mu)">3x de R$ 23,30 sem juros</div>
 <div class="verde" style="font-size:15px;display:flex;gap:6px;align-items:center">{ic('pix', 16)}R$ 66,41 no Pix (5% off)</div>
 <div style="display:flex;gap:8px;margin-top:16px;font-size:15px"><span class="pill on">10 ml</span><span class="pill">30 ml</span></div>
 <div style="display:flex;gap:10px;align-items:center;margin-top:16px;font-size:14px;background:var(--ar);border-radius:12px;padding:11px 13px">{ic('caminhao', 20)}Chega em 3 dias úteis no seu CEP</div>
</div>{barra()}"""


def m2():
    passos = [("gota", "3 gotas no difusor, 30 minutos antes de deitar"), ("banho", "Ou 5 gotas na água do banho morno"), ("respira", "Apague as luzes e respire devagar")]
    ps = "".join(f'<div style="display:flex;gap:14px;align-items:center;padding:13px 0;border-bottom:1px solid var(--ln)"><span style="width:44px;height:44px;border-radius:12px;background:var(--ar);color:var(--vd);display:grid;place-items:center">{ic(i, 24)}</span><span style="font-size:16px">{x}</span></div>' for i, x in passos)
    barras = "".join(f'<div style="display:flex;align-items:center;gap:10px;font-size:13px;color:var(--mu)"><span style="width:10px">{5 - k}</span><span style="flex:1;height:7px;border-radius:9px;background:var(--ar);overflow:hidden"><i style="display:block;height:100%;width:{w}%;background:var(--vd)"></i></span></div>' for k, w in enumerate((88, 8, 2, 1, 1)))
    fts = "".join(f'<div style="height:96px;border-radius:12px;overflow:hidden"><img src="{f(n)}" style="width:100%;height:100%;object-fit:cover"></div>' for n in ("maos-spa", "cha-dois-copos", "banho-kit"))
    return f"""{mob_head()}
<div style="padding:22px 18px 130px">
 <h2 class="s" style="font-size:30px;color:var(--vd)">Como usar</h2>
 <div style="margin:8px 0 26px">{ps}</div>
 <h2 class="s" style="font-size:30px;color:var(--vd)">Avaliações</h2>
 <div style="display:flex;gap:18px;align-items:center;margin:12px 0 18px">
  <div><div class="s" style="font-size:52px;line-height:1;color:var(--vd)">4,9</div><div class="est">{''.join(ic('estrela', 14) for _ in range(5))}</div><div style="font-size:13px;color:var(--mu)">312 avaliações</div></div>
  <div style="flex:1;display:grid;gap:6px">{barras}</div></div>
 <div style="font-weight:600;font-size:15px;margin-bottom:10px">Fotos de clientes</div>
 <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px">{fts}</div>
</div>{barra()}"""


def m3():
    falta = 199 - PROD[0][2]
    up = "".join(f"""<div style="display:flex;align-items:center;gap:12px;padding:11px 0;border-top:1px solid var(--ln)">
<div class="fimg" style="width:54px;height:54px;border-radius:10px"><img src="{f(p[3])}"></div>
<div style="flex:1"><div style="font-weight:600;font-size:15px">{p[0]}</div><div style="font-size:14px;color:var(--mu)">{brl(p[2])}</div></div>
<span style="border:1px solid var(--vd);color:var(--vd);border-radius:99px;padding:7px 13px;font-size:14px;font-weight:600">+ Adicionar</span></div>""" for p in (PROD[1], PROD[2]))
    return f"""<div style="filter:blur(1.5px)">{m1()}</div>
<div style="position:fixed;inset:0;background:rgba(30,30,24,.45)"></div>
<div style="position:fixed;top:0;bottom:0;right:0;width:352px;background:var(--cr);display:flex;flex-direction:column;box-shadow:-10px 0 30px rgba(0,0,0,.2)">
 <div style="display:flex;justify-content:space-between;align-items:center;padding:20px 18px 14px"><h2 class="s" style="font-size:28px;color:var(--vd)">Sua sacola</h2><span style="font-size:26px;font-weight:300">×</span></div>
 <div style="margin:0 18px;padding:14px;border-radius:14px;background:var(--br)">
  <div style="font-size:14px">Faltam <b>{brl(falta)}</b> para o <b>frete grátis</b></div>
  <div style="height:8px;border-radius:9px;background:var(--ar);margin-top:9px;overflow:hidden"><i style="display:block;height:100%;width:{PROD[0][2] / 199 * 100:.0f}%;background:var(--vd)"></i></div></div>
 <div style="display:flex;gap:12px;align-items:center;padding:18px">
  <div class="fimg" style="width:76px;height:86px;border-radius:12px"><img src="{f('oleo-frasco')}" style="transform:scale(2.2)"></div>
  <div style="flex:1"><div style="font-weight:600">Óleo de lavanda</div><div style="font-size:14px;color:var(--mu)">10 ml · compra única</div><div style="display:flex;justify-content:space-between;margin-top:8px"><span class="pill" style="padding:3px 12px;font-size:14px">−&nbsp; 1 &nbsp;+</span><b style="font-weight:600">R$ 69,90</b></div></div></div>
 <div style="margin:0 18px;padding:14px 16px 6px;border-radius:14px;background:var(--br)">
  <div style="font-weight:600;font-size:15px">Complete seu ritual</div><div style="font-size:13px;color:var(--mu);margin-bottom:6px">Com os dois, o frete sai grátis</div>{up}</div>
 <div style="margin-top:auto;padding:16px 18px 28px;border-top:1px solid var(--ln);background:var(--br)">
  <div style="display:flex;justify-content:space-between;font-weight:600;margin-bottom:12px"><span>Subtotal</span><span>R$ 69,90</span></div>
  <span class="b1" style="width:100%;padding:16px">Finalizar compra</span>
  <div style="text-align:center;font-size:13px;color:var(--mu);margin-top:9px">5% off no Pix · parcele em até 3x</div></div>
</div>"""


def doc(corpo, extra=""):
    return f'<!doctype html><html><head><meta charset="utf-8">{FONTES}<style>{LOJA_CSS}{extra}</style></head><body>{corpo}</body></html>'


# ---------- lâminas (padrão dos posts da loadingconvert) ----------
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
.win{background:#fff;border:1px solid #E4E1DB;border-radius:18px;overflow:hidden;box-shadow:0 30px 70px rgba(60,50,30,.22);flex:none}
.wbar{height:34px;background:#F3F1ED;display:flex;gap:8px;align-items:center;padding:0 16px;border-bottom:1px solid #E4E0D8}
.wbar i{width:11px;height:11px;border-radius:50%;background:#D4CFC6}
.win .vista{overflow:hidden}.win .vista img{width:100%;display:block}
.fone{background:#0E0E10;border-radius:46px;padding:11px;box-shadow:0 30px 70px rgba(60,50,30,.28)}
.fone img{display:block;width:100%;border-radius:36px}
"""


def lamina(i, corpo, swipe=False, fundo=None, cor=None):
    arrow = "#0E0E10"
    direita = "arraste →" if swipe else "CRO para e-commerce"
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;600;700;800&display=block" rel="stylesheet">
<style>{SLIDE_CSS}</style></head><body{f' style="background:{fundo};color:{cor}"' if fundo else ''}>
<header><div class="brand">{g.LOGO.format(arrow=arrow)}<div><span>loading</span><b>convert</b></div></div><span class="count">{i}/{TOTAL}</span></header>
{corpo}
<footer><span>@loadingconvert</span><span>{direita}</span></footer></body></html>"""


def janela(tela, altura, pos="top"):
    return f'<div class="win"><div class="wbar"><i></i><i></i><i></i></div><div class="vista" style="height:{altura}px"><img src="{t(tela)}" style="object-position:{pos}"></div></div>'


def slides():
    capa = f"""<p style="margin-top:58px;font-size:24px;font-weight:700;letter-spacing:.12em;opacity:.55">ESTUDO DE LAYOUT · BEM-ESTAR</p>
<h1 style="font-size:76px;line-height:1.02;letter-spacing:-.05em;font-weight:800;margin-top:18px;max-width:900px">Uma loja que vende <span style="background:#C6F432;padding:0 12px;border-radius:8px">o ritual,</span> não o item solto.</h1>
<div style="position:absolute;left:70px;top:520px;width:840px;transform:perspective(2600px) rotateY(-14deg) rotateX(8deg) rotateZ(-5deg);transform-origin:left center">
 <div style="background:#18181A;border-radius:22px 22px 6px 6px;padding:16px 16px 22px;box-shadow:0 40px 80px rgba(60,50,30,.3)">
  <div style="height:470px;overflow:hidden;border-radius:6px"><img src="{t('home')}" style="width:100%;display:block"></div></div>
 <div style="height:22px;margin:0 -46px;background:linear-gradient(#D9D6D0,#A9A59D);border-radius:2px 2px 18px 18px"></div></div>
<div class="fone" style="position:absolute;right:56px;top:640px;width:284px;transform:rotate(4deg)"><img src="{t('m1')}"></div>"""
    s2 = f'<p class="cap"><i>1</i>Promessa, nota e frete grátis já na primeira dobra</p>{janela("home", 990)}'
    s3 = f'<p class="cap"><i>2</i>O ritual inteiro em um botão, já com o frete grátis</p>{janela("ritual", 990)}'
    s4 = f'<p class="cap"><i>3</i>Preço, Pix, parcelas e prazo antes do botão de compra</p>{janela("pdp", 990)}'
    s5 = f"""<p class="cap"><i>4</i>No celular, o botão de compra acompanha a rolagem</p>
<div style="display:flex;gap:34px;justify-content:center;margin-top:4px"><div class="fone" style="width:462px"><img src="{t('m1')}"></div><div class="fone" style="width:462px"><img src="{t('m2')}"></div></div>"""
    s6 = f"""<p class="cap"><i>5</i>Sacola que mostra quanto falta para o frete grátis</p>
<div style="display:flex;gap:40px;align-items:center;justify-content:center">
 <div class="fone" style="width:486px;flex:none"><img src="{t('m3')}"></div>
 <ul style="list-style:none;display:grid;gap:30px;font-size:30px;line-height:1.25;font-weight:600;width:390px">
  <li><b style="display:block;font-size:22px;letter-spacing:.08em;opacity:.5;margin-bottom:6px">BARRA DE PROGRESSO</b>O cliente vê quanto falta para não pagar frete.</li>
  <li><b style="display:block;font-size:22px;letter-spacing:.08em;opacity:.5;margin-bottom:6px">COMPLETE O RITUAL</b>Com os dois itens sugeridos, o pedido passa do valor do frete grátis.</li></ul></div>"""
    fim = f"""<div style="margin:auto 0;padding-top:40px">
<p style="font-size:26px;font-weight:700;letter-spacing:.12em;color:#C6F432">PARA MARCAS DE BEM-ESTAR</p>
<h2 style="font-size:84px;line-height:1.02;letter-spacing:-.05em;font-weight:800;margin-top:22px">Quer uma página assim para a sua marca?</h2>
<p style="font-size:36px;line-height:1.35;opacity:.7;margin-top:34px;max-width:860px">A gente começa pelo diagnóstico grátis: mostra o que trava as vendas da sua página hoje.</p>
<span style="display:inline-flex;margin-top:52px;padding:26px 44px;border-radius:999px;background:#C6F432;color:#0E0E10;font-size:36px;font-weight:800">Mande AUDITORIA no direct →</span></div>"""
    return [lamina(1, capa, swipe=True), lamina(2, s2, swipe=True), lamina(3, s3, swipe=True), lamina(4, s4, swipe=True),
            lamina(5, s5, swipe=True), lamina(6, s6, swipe=True), lamina(7, fim, fundo="#0E0E10", cor="#F5F3EE").replace('fill="#0E0E10"', 'fill="#C6F432"')]


HTML = AQUI / "wellness" / "_html"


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
        for nome, html, w, h, dsf in (("home", home(), 1440, 1500, 1.5), ("ritual", ritual(), 1440, 1500, 1.5), ("pdp", pdp(), 1440, 1500, 1.5),
                                      ("m1", doc(m1(), MOB_CSS), 390, 844, 3), ("m2", doc(m2(), MOB_CSS), 390, 844, 3), ("m3", doc(m3(), MOB_CSS), 390, 844, 3)):
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=dsf)
            abrir(pg, nome, html if html.startswith("<!doctype") else doc(html))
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
