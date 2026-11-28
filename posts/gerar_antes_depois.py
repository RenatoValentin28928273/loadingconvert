"""Carrossel "Atual x Proposta" da loadingconvert (redesign comentado de uma PDP fictícia).

Uso: python posts/gerar_antes_depois.py
Saída: posts/out/post-19-slide-01..09.jpg (1080x1350)
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)
POST = 19

CORES = {"verde": ("#8FA58A", "#5F7A5C", "#40563F"), "areia": ("#E3D3B8", "#C9B189", "#A58C63"),
         "grafite": ("#6A6D73", "#3F4247", "#26282C"), "terra": ("#D59A78", "#B56E48", "#874A2C")}


def garrafa(cor="verde", w=150):
    a, b, c = CORES[cor]
    i = f"g{cor}{w}"
    return f"""<svg viewBox="0 0 120 320" width="{w}" height="{w * 320 / 120:.0f}">
<defs><linearGradient id="{i}" x1="0" x2="1"><stop offset="0" stop-color="{c}"/><stop offset=".22" stop-color="{b}"/><stop offset=".42" stop-color="{a}"/><stop offset=".7" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient>
<linearGradient id="{i}m" x1="0" x2="1"><stop offset="0" stop-color="#8C8F94"/><stop offset=".4" stop-color="#F1F2F3"/><stop offset="1" stop-color="#7B7E83"/></linearGradient>
<linearGradient id="{i}t" x1="0" x2="1"><stop offset="0" stop-color="#17181A"/><stop offset=".4" stop-color="#4A4D52"/><stop offset="1" stop-color="#111214"/></linearGradient></defs>
<ellipse cx="60" cy="308" rx="52" ry="8" fill="#000" opacity=".16"/>
<path d="M44 4h32a6 6 0 0 1 6 6v34H38V10a6 6 0 0 1 6-6z" fill="url(#{i}t)"/>
<rect x="36" y="44" width="48" height="11" rx="2" fill="url(#{i}m)"/>
<path d="M38 55h44c4 22 24 30 24 62v170a20 20 0 0 1-20 20H34a20 20 0 0 1-20-20V117c0-32 20-40 24-62z" fill="url(#{i})"/>
<rect x="14" y="290" width="92" height="3" fill="#000" opacity=".12"/>
<path d="M31 122c0-20 8-28 13-46" stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none" opacity=".35"/>
<rect x="28" y="128" width="6" height="140" rx="3" fill="#fff" opacity=".22"/></svg>"""


CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden}
body{font-family:'Inter Tight',sans-serif;-webkit-font-smoothing:antialiased;position:relative}
.capa{background:radial-gradient(900px 700px at 100% 0%,#DDFB78 0%,#C6F432 45%,#B4E51F 100%);color:#0E0E10;padding:52px 48px}
.expl{background:#F5F3EE;color:#0E0E10;padding:64px 72px;display:flex;flex-direction:column}
.fim{background:#0E0E10;color:#F5F3EE;padding:80px 84px;display:flex;flex-direction:column}
.marca{display:flex;align-items:center;gap:14px;font-size:27px}.marca b{font-weight:800}.marca span{opacity:.65}
.topo{display:flex;justify-content:space-between;align-items:center}
.conta{font-size:24px;font-weight:600;opacity:.6}
h1{font-size:62px;line-height:1.04;letter-spacing:-.045em;font-weight:800;margin-top:22px;text-wrap:balance}
.rot{position:absolute;top:262px;font-size:30px;font-weight:800;letter-spacing:-.02em;width:430px;text-align:center}
.rot em{font-style:normal;background:#0E0E10;color:#C6F432;padding:4px 18px;border-radius:99px}
.rot u{text-decoration:none;background:rgba(14,14,16,.14);padding:4px 18px;border-radius:99px}
.fone{position:absolute;top:326px;width:430px;height:962px;background:#fff;border-radius:40px;border:9px solid #0E0E10;overflow:hidden;box-shadow:0 26px 60px rgba(40,60,0,.28);color:#17181A}
#f1{left:36px}#f2{left:512px}
.nota{position:absolute;bottom:20px;left:0;right:0;text-align:center;font-size:19px;font-weight:600;opacity:.62}
.dot{position:absolute;width:52px;height:52px;border-radius:50%;background:#0E0E10;color:#C6F432;display:grid;place-items:center;font-weight:800;font-size:26px;left:1004px;z-index:5}
.fio{position:absolute;height:3px;background:#0E0E10;z-index:4}

/* loja */
.loja{font-size:18px;line-height:1.3}
.bar{background:#17181A;color:#fff;text-align:center;font-size:16px;font-weight:600;padding:9px}
.cab{display:flex;justify-content:space-between;align-items:center;padding:13px 20px;font-weight:800;letter-spacing:.16em;font-size:19px;border-bottom:1px solid #ECECEC}
.cab i{font-style:normal;font-weight:400;font-size:24px;letter-spacing:0}
.foto{display:flex;align-items:center;justify-content:center;background:#EEEAE2;position:relative;overflow:hidden}
.p{padding:14px 20px}
.tit{font-size:24px;font-weight:700;letter-spacing:-.02em;line-height:1.15}
.mut{color:#6F7176}
.sel{border:1px solid #DDD;border-radius:8px;padding:12px 14px;display:flex;justify-content:space-between;margin-top:10px;font-size:17px;color:#444}
.btn{background:#1F7A4D;color:#fff;font-weight:800;text-align:center;border-radius:12px;padding:16px;font-size:20px}
.est{color:#F0A11A;letter-spacing:1px}
.sw{display:flex;gap:12px}.sw span{width:40px;height:40px;border-radius:50%;border:3px solid #fff;box-shadow:0 0 0 1px #D5D5D5}.sw .on{box-shadow:0 0 0 3px #17181A}
.tam{display:flex;gap:9px}.tam span{border:1.5px solid #CFCFCF;border-radius:10px;padding:8px 15px;font-weight:600;font-size:17px}
.tam .on{background:#17181A;color:#fff;border-color:#17181A}.tam .off{color:#B4B4B4;text-decoration:line-through;border-style:dashed}
.lin{display:flex;gap:10px;align-items:center}
.cx{border:1.5px solid #E2E2E2;border-radius:12px;padding:12px 14px}
.fixa{position:absolute;left:0;right:0;bottom:0;background:#fff;border-top:1px solid #E5E5E5;box-shadow:0 -10px 24px rgba(0,0,0,.08);padding:13px 18px 18px;display:flex;gap:14px;align-items:center}
.pix{color:#0F7B5F;font-weight:700}

/* slides de explicação */
.num{width:104px;height:104px;border-radius:50%;background:#0E0E10;color:#C6F432;display:grid;place-items:center;font-weight:800;font-size:54px;flex:none}
h2{font-size:58px;line-height:1.06;letter-spacing:-.04em;font-weight:800;text-wrap:balance}
.cart{border-radius:30px;padding:34px 38px 40px;position:relative;background:#fff;border:2px solid #E2DED5}
.cart.dep{border:5px solid #9BD10F}
.cart .et{font-size:22px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;margin-bottom:18px;color:#8A867C}
.cart.dep .et{color:#5C8200}
.por{font-size:39px;line-height:1.36;color:#4A4841;text-wrap:pretty}
.por b{color:#0E0E10}
.esc{display:flex;justify-content:center;align-items:center}
.zoom{zoom:2.12}
.pe{display:flex;justify-content:space-between;font-size:24px;font-weight:600;color:#6B6860;border-top:2px solid #DDD8CD;padding-top:24px;margin-top:auto}
.pill{display:inline-block;background:#C6F432;color:#0E0E10;font-weight:800;font-size:36px;padding:26px 44px;border-radius:99px;margin-top:52px;align-self:flex-start}
"""

LOGO = """<svg width="58" height="24" viewBox="0 0 56 20"><g fill="currentColor"><rect width="8" height="20" rx="2" opacity=".35"/><rect x="12" width="8" height="20" rx="2" opacity=".6"/><rect x="24" width="8" height="20" rx="2" opacity=".85"/></g><path d="M36 0h10l10 10-10 10H36l10-10z" fill="{c}"/></svg>"""
TOTAL = 9


def topo(n, c="#0E0E10"):
    return f'<div class="topo"><div class="marca">{LOGO.format(c=c)}<div><span>loading</span><b>convert</b></div></div><span class="conta">{n}/{TOTAL}</span></div>'


def doc(classe, corpo, script=""):
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;600;700;800&display=block" rel="stylesheet">
<style>{CSS}</style></head><body class="{classe}">{corpo}<script>{script}</script></body></html>"""


CAB = '<div class="cab"><i>☰</i><span>OLMEIRA</span><i>⌕</i></div>'

# ---- peças reutilizadas na capa e nos zooms ----
# floco de neve em traço
FLOCO = """<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="#2E8BC0" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" style="flex:none"><g><path d="M12 2v20M9 4.5l3 3 3-3M9 19.5l3-3 3 3"/><path d="M12 2v20M9 4.5l3 3 3-3M9 19.5l3-3 3 3" transform="rotate(60 12 12)"/><path d="M12 2v20M9 4.5l3 3 3-3M9 19.5l3-3 3 3" transform="rotate(120 12 12)"/></g></svg>"""
BENEF = f'<div style="display:flex;align-items:center;gap:7px;font-size:18px;color:#3F5A3C;font-weight:600;margin-top:4px">{FLOCO}<span>Água gelada por até 24 horas</span></div>'
GALERIA = f"""<div class="foto" style="height:238px;justify-content:flex-start;background:#fff;gap:8px">
<div class="foto" style="width:344px;height:238px;flex:none">{garrafa("verde", 84)}<span style="position:absolute;left:12px;bottom:12px;background:#fff;border-radius:99px;padding:3px 12px;font-size:15px;font-weight:700">1/6</span></div>
<div class="foto" style="width:344px;height:238px;flex:none;background:#DFE5DA;justify-content:flex-start;padding-left:4px">{garrafa("verde", 104)}</div></div>"""
NOTA = '<div style="font-size:17px"><span class="est">★★★★★</span> <b>4,8</b> <span class="mut">(236 avaliações)</span></div>'
PRECO = '<div><div class="lin"><b style="font-size:28px;letter-spacing:-.02em">R$ 189,90</b><span class="mut" style="font-size:17px">3x de R$ 63,30 sem juros</span></div><div class="pix" style="font-size:18px;margin-top:2px">R$ 180,41 no Pix (5% off)</div></div>'
COR = '<div><div style="font-size:16px;margin-bottom:7px">Cor: <b>Verde</b></div><div class="sw"><span class="on" style="background:#5F7A5C"></span><span style="background:#C9B189"></span><span style="background:#3F4247"></span><span style="background:#B56E48"></span></div></div>'
TAM = '<div><div style="font-size:16px;margin-bottom:7px">Tamanho: <b>750 ml</b></div><div class="tam"><span>500 ml</span><span class="on">750 ml</span><span class="off">1 L</span></div></div>'
FRETE = '<div class="cx" style="font-size:16px"><div style="display:flex;justify-content:space-between"><b>CEP 01310-100</b><u style="color:#1F7A4D">alterar</u></div><div style="margin-top:4px">Chega em <b>2 dias úteis</b> · R$ 14,90</div></div>'
SELOS = '<div style="font-size:16px;display:grid;gap:6px"><div class="lin"><b style="color:#1F7A4D">↺</b> Troca grátis em até 30 dias</div><div class="lin"><b style="color:#1F7A4D">✓</b> Garantia de 12 meses</div></div>'
FIXA_IN = '<div style="line-height:1.15"><b style="font-size:21px">R$ 189,90</b><div class="mut" style="font-size:14px">750 ml · Verde</div></div><div class="btn" style="flex:1;padding:15px">Comprar agora</div>'

ATUAL = f"""<div class="loja">{CAB}
<div class="foto" style="height:390px">{garrafa("verde", 122)}<span style="position:absolute;left:12px;top:46%;background:#fff;width:34px;height:34px;border-radius:50%;display:grid;place-items:center">‹</span><span style="position:absolute;right:12px;top:46%;background:#fff;width:34px;height:34px;border-radius:50%;display:grid;place-items:center">›</span></div>
<div class="p"><div class="tit">Garrafa Térmica Inox 750 ml</div><div style="font-size:20px;margin-top:8px">R$ 189,90</div>
<div class="sel"><span>Cor: Verde</span><span>⌄</span></div><div class="sel"><span>Tamanho: 750 ml</span><span>⌄</span></div>
<div style="display:flex;gap:18px;margin-top:14px;font-size:18px;border:1px solid #DDD;border-radius:8px;padding:9px 16px;width:max-content"><span>−</span><span>1</span><span>+</span></div>
<p class="mut" style="font-size:16px;margin-top:16px;line-height:1.4">Garrafa térmica produzida em aço inoxidável com parede dupla e isolamento a vácuo, tampa rosqueável com vedação em silicone, acabamento fosco e base antiderrapante. Produto indicado para bebidas quentes e frias.</p>
<div style="border:1.5px solid #8D8D8D;color:#555;border-radius:8px;text-align:center;padding:12px;margin-top:16px;font-size:17px">Adicionar ao carrinho</div></div></div>"""

PROPOSTA = f"""<div class="loja"><div class="bar">Frete grátis acima de R$ 199</div>{CAB}
<div data-n="1">{GALERIA}</div>
<div class="p" style="display:grid;gap:17px;padding-top:14px">
<div data-n="2" style="display:grid;gap:9px"><div><div class="tit">Garrafa Térmica Inox 750 ml</div>{BENEF}</div>{NOTA}</div><div data-n="3">{PRECO}</div><div data-n="4">{COR}</div><div>{TAM}</div>
<div data-n="5">{FRETE}</div><div data-n="6">{SELOS}</div></div>
<div class="fixa" data-n="7">{FIXA_IN}</div></div>"""

FIOS = """
document.querySelectorAll('#f2 [data-n]').forEach(function(el){
  var r=el.getBoundingClientRect(), y=r.top+r.height/2;
  if(el.dataset.n==='1') y=r.top+r.height*.45;
  if(el.dataset.n==='7') y=r.top+r.height/2-4;
  var d=document.createElement('div');d.className='dot';d.textContent=el.dataset.n;d.style.top=(y-26)+'px';document.body.appendChild(d);
  var f=document.createElement('div');f.className='fio';f.style.top=(y-1.5)+'px';f.style.left='938px';f.style.width='68px';document.body.appendChild(f);
});"""


def capa():
    return doc("capa", f"""{topo(1)}<h1>7 ajustes que fizemos nesta página de produto</h1>
<div class="rot" style="left:36px"><u>Atual</u></div><div class="rot" style="left:512px"><em>Proposta</em></div>
<div class="fone" id="f1">{ATUAL}</div><div class="fone" id="f2">{PROPOSTA}</div>
<div class="nota">Arraste para ver o porquê de cada um →</div>""", FIOS)


def zoom(html, w=392):
    return f'<div class="esc"><div class="zoom loja" style="width:{w}px">{html}</div></div>'


def explica(n, titulo, antes, depois, porque):
    return doc("expl", f"""{topo(n + 1)}
<div style="display:flex;flex-direction:column;justify-content:space-evenly;flex:1;padding:14px 0 22px">
<div style="display:flex;gap:28px;align-items:center"><div class="num">{n}</div><h2>{titulo}</h2></div>
<div><div class="cart"><div class="et">Antes</div>{antes}</div>
<div class="cart dep" style="margin-top:26px"><div class="et">Depois</div>{depois}</div></div>
<p class="por">{porque}</p></div>
<div class="pe"><span>@loadingconvert</span><span>CRO para e-commerce</span></div>""")


FOTO_ANTES = f'<div class="foto" style="height:176px;border-radius:16px">{garrafa("verde", 55)}</div>'
FOTO_DEPOIS = f"""<div class="foto" style="height:240px;background:#fff;justify-content:flex-start;gap:14px;border-radius:16px">
<div class="foto" style="width:700px;height:240px;flex:none;border-radius:16px">{garrafa("verde", 78)}<span style="position:absolute;left:18px;bottom:18px;background:#fff;border-radius:99px;padding:5px 18px;font-size:23px;font-weight:700">1/6</span></div>
<div class="foto" style="width:400px;height:240px;flex:none;background:#DFE5DA;border-radius:16px;justify-content:flex-start;padding-left:26px">{garrafa("verde", 130)}</div></div>"""

SLIDES = [
    capa(),
    explica(1, "A foto seguinte aparece na borda", FOTO_ANTES, FOTO_DEPOIS,
            "Uma foto sozinha parece a única. <b>Um pedaço da próxima e o contador 1/6</b> mostram que há mais para ver e convidam a arrastar."),
    explica(2, "Benefício e nota junto do nome", zoom('<div class="tit">Garrafa Térmica Inox 750 ml</div>'),
            zoom(f'<div class="tit">Garrafa Térmica Inox 750 ml</div>{BENEF}<div style="margin-top:9px">{NOTA}</div>'),
            "O nome diz o que é. <b>O benefício diz por que comprar</b>, e a nota mostra que outras pessoas aprovaram. Tudo antes do preço."),
    explica(3, "Parcela e Pix ao lado do preço", zoom('<div style="font-size:22px">R$ 189,90</div>'), zoom(PRECO),
            "Preço solto deixa a conta para o cliente. Mostre <b>a parcela e o valor no Pix</b> na mesma olhada, sem depender do checkout."),
    explica(4, "Opções à vista, sem menu escondido",
            zoom('<div class="sel" style="margin-top:0"><span>Cor: Verde</span><span>⌄</span></div>'),
            zoom(f'<div style="display:grid;gap:14px">{COR}{TAM}</div>'),
            "No menu, o cliente só vê as opções depois de tocar. Com <b>cores e tamanhos abertos</b>, ele escolhe com um toque e já sabe o que esgotou."),
    explica(5, "Frete e prazo antes do carrinho", zoom('<div class="mut" style="font-size:19px">Frete calculado no checkout</div>'), zoom(FRETE),
            "Custo que aparece só no fim vira surpresa. <b>Prazo e valor na página</b> respondem a pergunta antes que ela vire abandono."),
    explica(6, "Troca e garantia perto da decisão", zoom('<div class="mut" style="font-size:19px">Política de trocas (no rodapé)</div>'), zoom(SELOS),
            "A dúvida “e se eu não gostar?” aparece na hora de comprar. <b>A resposta precisa estar ali</b>, e só vale se a loja cumprir de verdade."),
    explica(7, "Botão de compra sempre na tela",
            zoom('<div style="border:1.5px solid #8D8D8D;color:#555;border-radius:8px;text-align:center;padding:12px;font-size:17px">Adicionar ao carrinho</div>'),
            zoom(f'<div style="display:flex;gap:14px;align-items:center">{FIXA_IN}</div>'),
            "Quem já decidiu não deveria procurar o botão. <b>Fixo no rodapé, com cor própria</b>, ele mostra o preço e a opção escolhida."),
    doc("fim", f"""<div style="color:#F5F3EE">{topo(9, "#C6F432")}</div><div style="margin:auto 0"><h2 style="font-size:92px;line-height:1.03">Quais desses 7 faltam na <span style="color:#C6F432">sua página?</span></h2>
<p style="font-size:38px;line-height:1.4;color:#A3A19B;margin-top:36px">Faça o diagnóstico grátis no link da bio. Ele analisa a sua página e mostra o que corrigir primeiro.</p>
<span class="pill">Diagnóstico grátis no link da bio</span></div>
<div class="pe" style="border-color:#2A2A30;color:#A3A19B;margin:0"><span>@loadingconvert</span><span>Salve para o próximo layout</span></div>"""),
]


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for i, html in enumerate(SLIDES, 1):
            pg.set_content(html, wait_until="networkidle")
            pg.evaluate("document.fonts.ready")
            est = pg.evaluate("""() => { const r=[]; document.querySelectorAll('.fone .loja').forEach(l=>{const f=l.parentElement; if(l.scrollHeight>f.clientHeight) r.push('fone '+l.scrollHeight+'>'+f.clientHeight)}); const fx=document.querySelector('#f2 .fixa'); if(fx){const s6=document.querySelector('#f2 [data-n="6"]').getBoundingClientRect(); if(s6.bottom>fx.getBoundingClientRect().top-4) r.push('barra cobre selos '+Math.round(s6.bottom-fx.getBoundingClientRect().top)); const ds=[...document.querySelectorAll('.dot')].map(d=>d.getBoundingClientRect().top).sort((a,b)=>a-b); ds.forEach((y,i)=>{if(i&&y-ds[i-1]<54) r.push('pontos '+i+'/'+(i+1)+' a '+Math.round(y-ds[i-1]))})} const pe=document.querySelector('.expl .pe'); if(pe&&pe.getBoundingClientRect().bottom>1350) r.push('pe '+pe.getBoundingClientRect().bottom); document.querySelectorAll('.cart').forEach(c=>{if(c.scrollWidth>c.clientWidth+2) r.push('cart largo')}); return r }""")
            pg.screenshot(path=str(OUT / f"post-{POST}-slide-{i:02d}.jpg"), type="jpeg", quality=92)
            print(i, est or "ok")
        b.close()


if __name__ == "__main__":
    main()
