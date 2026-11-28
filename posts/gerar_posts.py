"""Gera as artes dos posts do Instagram da loadingconvert (JPEG 1080x1350).

Uso: python posts/gerar_posts.py
Saída: posts/out/post-XX-slide-YY.jpg
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden}
body{font-family:'Inter Tight',sans-serif;-webkit-font-smoothing:antialiased;background:var(--bg);color:var(--fg);
     display:flex;flex-direction:column;padding:80px 84px}
.dark{--bg:#0E0E10;--fg:#F5F3EE;--mut:#A3A19B;--acc:#C6F432;--line:#2A2A30;--hlbg:transparent;--hlfg:#C6F432}
.lime{--bg:#C6F432;--fg:#0E0E10;--mut:rgba(14,14,16,.68);--acc:#0E0E10;--line:rgba(14,14,16,.18);--hlbg:#0E0E10;--hlfg:#C6F432}
.light{--bg:#F5F3EE;--fg:#0E0E10;--mut:#5E5C57;--acc:#0E0E10;--line:rgba(14,14,16,.14);--hlbg:#C6F432;--hlfg:#0E0E10}
.hl{background:var(--hlbg);color:var(--hlfg);padding:0 .12em;box-decoration-break:clone;-webkit-box-decoration-break:clone}
header{display:flex;justify-content:space-between;align-items:center;font-size:30px}
.brand{display:flex;align-items:center;gap:16px}
.brand b{font-weight:800}.brand span{opacity:.65}
.count{font-size:26px;color:var(--mut);font-weight:600}
main{flex:1;display:flex;flex-direction:column;justify-content:center}
footer{display:flex;justify-content:space-between;align-items:center;font-size:26px;color:var(--mut);font-weight:600;
       border-top:2px solid var(--line);padding-top:28px}
.swipe{color:var(--fg)}
.loadbar{display:flex;gap:10px;margin-bottom:44px}
.loadbar i{width:44px;height:18px;border-radius:5px;background:var(--fg);opacity:.18}
.loadbar i.on{opacity:1;background:var(--acc)}
.dark .loadbar i.on{background:#C6F432}
.eyebrow{font-size:28px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--mut);margin-bottom:28px}
h1{font-size:104px;line-height:1.12;letter-spacing:-.045em;font-weight:800}
h2{font-size:78px;line-height:1.14;letter-spacing:-.04em;font-weight:800}
.sub{font-size:38px;line-height:1.35;color:var(--mut);margin-top:40px;max-width:860px}
.num{font-size:200px;font-weight:800;letter-spacing:-.06em;line-height:.9;color:var(--acc);margin-bottom:36px}
.dark .num{color:#C6F432}
.body{font-size:40px;line-height:1.4;color:var(--mut);margin-top:36px}
.pill{display:inline-flex;align-self:flex-start;margin-top:56px;padding:26px 44px;border-radius:999px;font-size:36px;font-weight:800;
      background:var(--fg);color:var(--bg)}
.dark .pill{background:#C6F432;color:#0E0E10}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:28px;margin-top:56px}
.col{border:2px solid var(--line);border-radius:28px;padding:40px 36px}
.col.good{background:#0E0E10;color:#F5F3EE;border-color:#0E0E10}
.col h3{font-size:34px;font-weight:800;margin-bottom:26px}
.col li{list-style:none;font-size:30px;line-height:1.3;margin-bottom:20px;padding-left:40px;position:relative}
.col li::before{content:'—';position:absolute;left:0;opacity:.5}
.col.good li::before{content:'→';color:#C6F432;opacity:1;font-weight:800}
.big{font-size:150px;font-weight:800;letter-spacing:-.05em;line-height:1}
.math{margin-top:48px;border-top:2px solid var(--line);padding-top:36px;font-size:32px;line-height:1.5;color:var(--mut)}
.math b{color:var(--fg)}
h1,h2,.big{text-wrap:balance;hyphens:none}
.sub,.body,.math,.col li,.eyebrow{text-wrap:pretty;hyphens:none}
.nb{white-space:nowrap}
.dark .hl{padding:0}
"""

LOGO = """<svg width="62" height="26" viewBox="0 0 56 20"><g fill="currentColor">
<rect x="0" y="0" width="8" height="20" rx="2" opacity=".35"/><rect x="12" y="0" width="8" height="20" rx="2" opacity=".6"/>
<rect x="24" y="0" width="8" height="20" rx="2" opacity=".85"/></g>
<path d="M36 0h10l10 10-10 10H36l10-10z" fill="{arrow}"/></svg>"""


def nobreak(html):
    import re
    html = html.replace("e-commerce", "e&#8209;commerce")
    html = re.sub(r"R\$ (\d)", r"R$&nbsp;\g<1>", html)
    html = re.sub(r"(\d) (mil|pedidos|minutos|segundos)", r"\g<1>&nbsp;\g<2>", html)
    return html


def page(theme, main, idx=None, total=None, swipe=False):
    main = nobreak(main)
    arrow = "#C6F432" if theme == "dark" else "#0E0E10"
    count = f'<span class="count">{idx}/{total}</span>' if total and total > 1 else ""
    right = '<span class="swipe">arraste →</span>' if swipe else ("<span>CRO para e-commerce</span>")
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;600;700;800&display=block" rel="stylesheet">
<style>{CSS}</style></head><body class="{theme}">
<header><div class="brand">{LOGO.format(arrow=arrow)}<div><span>loading</span><b>convert</b></div></div>{count}</header>
<main>{main}</main>
<footer><span>@loadingconvert</span>{right}</footer></body></html>"""


def loadbar(on=4):
    return '<div class="loadbar">' + "".join(f'<i class="{"on" if i < on else ""}"></i>' for i in range(4)) + "</div>"


def cover(eyebrow, title, sub=""):
    s = f'<p class="sub">{sub}</p>' if sub else ""
    return f'{loadbar()}<p class="eyebrow">{eyebrow}</p><h1>{title}</h1>{s}'


def point(n, title, body):
    return f'<div class="num">{n}</div><h2>{title}</h2><p class="body">{body}</p>'


def cta(title, body, button):
    return f'{loadbar()}<h2>{title}</h2><p class="body">{body}</p><span class="pill">{button}</span>'


DM = "Mande AUDITORIA no direct →"

POSTS = [
    # 1 — lime (canto inferior direito do grid)
    ("lime", [cover("Prazer, loadingconvert",
                    'Você gera tráfego.<br><span class="hl">Nós convertemos.</span>',
                    "Um time de CRO, design e desenvolvimento para e-commerce brasileiro. A gente transforma clique pago em venda.")]),
    # 2 — carrossel: 5 sinais
    ("dark", [
        cover("Checklist rápido", '5 sinais de que sua página de produto está <span class="hl">queimando seu anúncio</span>'),
        point("01", "O título descreve o produto, não o resultado.",
              '"Whey Protein 900g" informa. "Mais proteína por dose, sem gosto de giz" vende.'),
        point("02", "O preço aparece antes do motivo para pagar.",
              "Se o cliente vê R$ 199 antes de entender o valor, ele vai comparar com o concorrente mais barato."),
        point("03", "Frete e prazo só aparecem no checkout.",
              "Surpresa no checkout faz o cliente abandonar o carrinho. Coloque a consulta de CEP na própria página."),
        point("04", "A prova social está escondida no rodapé.",
              "Nota, número de avaliações e fotos de clientes precisam ficar perto do botão de compra."),
        point("05", "No celular, o botão de compra some.",
              "A maior parte do tráfego de anúncio vem do celular. Um botão fixo na tela resolve."),
        cta("Achou 2 ou mais na sua loja?", "A gente analisa a sua página de graça e te mostra o que ajustar primeiro.", DM),
    ]),
    # 3 — light: a conta
    ("light", [f'''{loadbar()}<p class="eyebrow">Faça a conta</p>
        <div class="big nb">1,0% → <span class="hl">1,3%</span></div>
        <h2 style="margin-top:32px">de conversão = <span class="hl">+30% de faturamento.</span></h2>
        <p class="body">Mesmo anúncio. Mesmo orçamento.</p>
        <div class="math">Exemplo: <b>30 mil visitas</b> por mês e <b>ticket de R$ 180</b>.<br>
        300 pedidos viram <b>390 pedidos</b>. São <b>R$ 16.200 a mais por mês</b>, sem gastar 1 real a mais em mídia.</div>''']),
    # 4 — carrossel: anatomia
    ("dark", [
        cover("Salve este post", 'A anatomia de uma <span class="hl">página de produto que vende</span>'),
        point("01", "Promessa clara no topo.", "Título com o resultado que o cliente quer, e não com o nome técnico do produto."),
        point("02", "Fotos que respondem dúvidas.", "Produto em uso, tamanho real, textura, embalagem. Cada foto derruba uma objeção."),
        point("03", "A oferta inteira à vista.", "Preço, parcelamento, desconto no Pix e kits na mesma tela, sem precisar rolar."),
        point("04", "Prova social perto do botão.", "Nota média, quantidade de avaliações e fotos de clientes reais."),
        point("05", "Frete, prazo e garantia.", "Consulta de CEP e política de troca visíveis, sem o cliente ter que procurar."),
        point("06", "FAQ com as objeções reais.", "Pegue as perguntas que chegam no WhatsApp e no SAC e responda na própria página."),
        cta("Quantos desses sua página tem?", "Salve para usar no próximo layout e mande para quem cuida da sua loja.", "Siga @loadingconvert"),
    ]),
    # 5 — lime: manifesto (centro do grid)
    ("lime", [cover("O que ninguém te fala",
                    'Seu tráfego não é o problema.<br><span class="hl">Sua página é.</span>',
                    "Antes de aumentar o orçamento de anúncio, conserte o lugar para onde o clique está indo.")]),
    # 6 — dark: carrinho abandonado
    ("dark", [f'''{loadbar(3)}<p class="eyebrow">Dica de CRO</p>
        <h1>Carrinho abandonado <span class="hl">não é problema de checkout.</span></h1>
        <p class="sub">É surpresa. Frete, prazo e parcelamento precisam aparecer antes do botão de compra, e não depois.</p>''']),
    # 7 — light: comparativo
    ("light", [f'''<p class="eyebrow">Por que fazemos diferente</p>
        <h2>Página bonita não é <span class="hl">página que vende.</span></h2>
        <div class="cols">
          <div class="col"><h3>Do jeito comum</h3><ul>
            <li>Um freelancer no design, outro no código</li><li>Layout feito no achismo</li>
            <li>Ninguém mede depois da entrega</li><li>Cada ajuste vira um novo orçamento</li></ul></div>
          <div class="col good"><h3>Na loadingconvert</h3><ul>
            <li>CRO, design e dev no mesmo time</li><li>Decisão baseada em dados</li>
            <li>Você aprova o layout antes do código</li><li>Medição pronta para comparar antes e depois</li></ul></div>
        </div>''']),
    # 8 — carrossel: auditoria em 60s
    ("dark", [
        cover("Auditoria em 60 segundos", 'As 4 coisas que a gente <span class="hl">olha primeiro</span> na sua loja'),
        point("01", "Os 3 primeiros segundos no celular.",
              "Abra sua página no 4G. Dá para entender o que é, para quem é e quanto custa sem rolar?"),
        point("02", "O caminho até o botão.", "Conte os toques até adicionar ao carrinho. Cada passo extra perde gente."),
        point("03", "Onde o cliente desiste.",
              "No Microsoft Clarity, que é grátis, você vê gravações e mapas de calor de onde as pessoas param, clicam e saem."),
        point("04", "O anúncio bate com a página?",
              'Se o anúncio promete "kit com 30% off" e a página abre no produto avulso, o clique morre ali.'),
        cta("Quer isso na sua loja?", "A gente faz essa análise ao vivo, em 30 minutos, e você fica com a lista de ajustes.", DM),
    ]),
    # 9 — lime: oferta (canto superior esquerdo — fixar)
    ("lime", [f'''{loadbar()}<p class="eyebrow">Vagas abertas este mês</p>
        <h1>Auditoria grátis da sua <span class="hl">página de produto.</span></h1>
        <p class="sub">30 minutos. Sua loja analisada ao vivo. Você sai com os ajustes priorizados, contratando a gente ou não.</p>
        <span class="pill">{DM}</span>''']),
]


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        pg = browser.new_page(viewport={"width": 1080, "height": 1350})
        for i, (theme, slides) in enumerate(POSTS, 1):
            total = len(slides)
            for j, html in enumerate(slides, 1):
                pg.set_content(page(theme, html, j, total, swipe=(total > 1 and j == 1)), wait_until="networkidle")
                pg.evaluate("document.fonts.ready")
                out = OUT / f"post-{i:02d}-slide-{j:02d}.jpg"
                pg.screenshot(path=str(out), type="jpeg", quality=92)
                print(out.name)
        browser.close()


if __name__ == "__main__":
    main()
