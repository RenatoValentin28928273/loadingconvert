"""Leva 2 de posts da loadingconvert (posts 10 a 18). Reaproveita o layout de gerar_posts.py.

Uso: python posts/gerar_leva2.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gerar_posts import OUT, page, cover, point, cta, loadbar, DM  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

EXTRA_CSS = """<style>
.phone{width:300px;height:540px;border:8px solid #0E0E10;border-radius:48px;position:relative;overflow:hidden;background:#fff;flex:none}
.phone .top{position:absolute;inset:0 0 46% 0;display:flex;align-items:center;justify-content:center;font-size:24px;color:#8A8882;font-weight:600;text-align:center;padding:20px}
.phone .zone{position:absolute;inset:54% 0 0 0;background:#C6F432;display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:800;color:#0E0E10}
.thumb{display:flex;gap:56px;align-items:center;margin-top:52px}
.thumb ul{list-style:none;display:grid;gap:22px}
.thumb li{font-size:32px;line-height:1.3;padding-left:44px;position:relative;text-wrap:pretty}
.thumb li::before{content:'✓';position:absolute;left:0;font-weight:800}
.pairs{margin-top:48px;display:grid;gap:22px}
.pair{display:grid;grid-template-columns:1fr 1fr;border:2px solid var(--line);border-radius:24px;overflow:hidden}
.pair div{padding:26px 30px;font-size:29px;line-height:1.3;text-wrap:pretty}
.pair .a{color:var(--mut)}
.pair .a s{text-decoration-thickness:2px}
.pair .b{background:#0E0E10;color:#F5F3EE;font-weight:700}
.pair small{display:block;font-size:20px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;margin-bottom:8px;text-decoration:none;opacity:.7}
.pair .b small{color:#C6F432;opacity:1}
</style>"""

POSTS = [
    # 10 — lime
    ("lime", [cover("Antes de culpar o anúncio",
                    'Antes de trocar de gestor de tráfego, <span class="hl">troque a página.</span>',
                    "Gestor novo, criativo novo e orçamento maior não resolvem nada se o clique continua caindo na mesma página.")]),
    # 11 — carrossel: prova social
    ("dark", [
        cover("Prova social", '6 provas que vendem <span class="hl">mais do que desconto</span>'),
        point("01", "Avaliações com foto.", "Foto de cliente real convence mais do que qualquer foto de estúdio."),
        point("02", "Número de avaliações perto do preço.", "“4,8 de 1.200 avaliações” ao lado do preço responde à dúvida na hora em que ela aparece."),
        point("03", "Vídeo de cliente usando.", "Um vídeo curto, gravado no celular, mostra o produto funcionando de verdade."),
        point("04", "Depoimento com nome e cidade.", "“Ana, Curitiba” é mais crível do que “cliente satisfeito”."),
        point("05", "Garantia explícita.", "Troca fácil e prazo claro, escritos perto do botão. Isso tira o risco da decisão."),
        point("06", "Onde a marca já apareceu.", "Imprensa, parceiros, influenciadores. Só use se for verdade."),
        cta("Sua página usa quantas?", "A gente mostra quais faltam na sua página e onde encaixar cada uma.", DM),
    ]),
    # 12 — light: teste do polegar
    ("light", [f'''<p class="eyebrow">Teste do polegar</p>
        <h2>Dá para comprar na sua loja <span class="hl">só com o polegar?</span></h2>
        <div class="thumb">
          <div class="phone"><div class="top">difícil de alcançar</div><div class="zone">zona do polegar</div></div>
          <ul><li>Botão de compra fixo na parte de baixo</li><li>Variações (tamanho, cor) fáceis de tocar</li>
              <li>CEP e quantidade sem zoom</li><li>Nada importante no topo da tela</li></ul>
        </div>''']),
    # 13 — carrossel: anúncio x página
    ("dark", [
        cover("Message match", 'O anúncio promete uma coisa. <span class="hl">A página mostra outra.</span>'),
        point("01", "A promessa do anúncio vira o título.", "Se o anúncio fala em “acabar com o frizz”, a página abre falando de frizz, e não do nome do produto."),
        point("02", "A oferta do anúncio aparece na primeira tela.", "Anunciou kit com 30% off? O kit com 30% off precisa ser a primeira coisa que o cliente vê."),
        point("03", "O criativo é a primeira imagem.", "O cliente clicou numa imagem. Mostre a mesma logo de cara, para ele saber que está no lugar certo."),
        point("04", "A linguagem é a mesma do público.", "Anúncio descontraído com página formal quebra a confiança. Mantenha o mesmo tom."),
        cta("Seu anúncio e sua página combinam?", "A gente compara os dois na auditoria e aponta onde o clique se perde.", DM),
    ]),
    # 14 — lime: loading (centro)
    ("lime", [cover("Velocidade também é conversão",
                    'Se sua página fica em loading, <span class="hl">o&nbsp;cliente não fica.</span>',
                    "Imagem pesada, app demais instalado e vídeo no topo da página. Cada segundo esperando é um cliente a menos.")]),
    # 15 — dark: desconto
    ("dark", [f'''{loadbar(3)}<p class="eyebrow">Verdade inconveniente</p>
        <h1>Desconto não conserta <span class="hl">página ruim.</span></h1>
        <p class="sub">Se o cliente não entendeu por que o produto vale o preço, 10% off só diminui a sua margem.</p>''']),
    # 16 — light: títulos
    ("light", [f'''<p class="eyebrow">Reescrevendo títulos</p>
        <h2>Descrever o produto <span class="hl">não é vender o produto.</span></h2>
        <div class="pairs">
          <div class="pair"><div class="a"><small>Descreve</small><s>Garrafa Térmica Inox 1L</s></div><div class="b"><small>Vende</small>Água gelada por 24h, mesmo no carro</div></div>
          <div class="pair"><div class="a"><small>Descreve</small><s>Camiseta 100% Algodão Pima</s></div><div class="b"><small>Vende</small>A camiseta que não deforma na lavagem</div></div>
          <div class="pair"><div class="a"><small>Descreve</small><s>Whey Protein Isolado 900g</s></div><div class="b"><small>Vende</small>27g de proteína por dose, sem estufar</div></div>
        </div>''']),
    # 17 — carrossel: FAQ
    ("dark", [
        cover("FAQ que vende", '5 perguntas que toda página de produto <span class="hl">precisa responder</span>'),
        point("01", "Quando chega?", "Prazo por região ou consulta de CEP. “Em até X dias úteis” já ajuda."),
        point("02", "E se eu não gostar?", "Política de troca em uma frase, sem obrigar o cliente a abrir outra página."),
        point("03", "Serve para mim?", "Tabela de medidas, compatibilidade ou para quem é e para quem não é."),
        point("04", "Como eu uso?", "Modo de uso em 3 passos, de preferência com imagem ou vídeo curto."),
        point("05", "É confiável?", "CNPJ, formas de pagamento, compra segura e canal de atendimento visíveis."),
        cta("Dica de ouro:", "Leia as últimas 50 mensagens do WhatsApp e do SAC. As perguntas que se repetem são o seu FAQ.", "Siga @loadingconvert"),
    ]),
    # 18 — lime: oferta (canto superior esquerdo)
    ("lime", [f'''{loadbar()}<p class="eyebrow">Auditoria grátis</p>
        <h1>Sua loja carrega. <span class="hl">Mas converte?</span></h1>
        <p class="sub">Em 30 minutos, a gente analisa sua página ao vivo e te entrega os ajustes por ordem de impacto.</p>
        <span class="pill">{DM}</span>''']),
]


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        pg = browser.new_page(viewport={"width": 1080, "height": 1350})
        for i, (theme, slides) in enumerate(POSTS, 10):
            total = len(slides)
            for j, html in enumerate(slides, 1):
                doc = page(theme, html, j, total, swipe=(total > 1 and j == 1)).replace("</head>", EXTRA_CSS + "</head>")
                pg.set_content(doc, wait_until="networkidle")
                pg.evaluate("document.fonts.ready")
                pg.screenshot(path=str(OUT / f"post-{i:02d}-slide-{j:02d}.jpg"), type="jpeg", quality=92)
                print(f"post-{i:02d}-slide-{j:02d}.jpg")
        browser.close()


if __name__ == "__main__":
    main()
