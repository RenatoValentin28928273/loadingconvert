"""Gera as capas e os stories dos destaques da @loadingconvert (1080x1920, JPEG).

Uso: python gerar_destaques.py
Textos tirados do site no ar. Se preço, prazo ou garantia mudar no site, gere de novo.
"""
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
OUT, TMP = AQUI / "out", AQUI / "_html"
LOGO = (AQUI.parent.parent / "logo.svg").read_text(encoding="utf-8").replace('role="img"', 'width="330" height="76" role="img"')

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1920px;overflow:hidden;background:#0e0e10;color:#f5f3ee;font-family:'Inter Tight',sans-serif;-webkit-font-smoothing:antialiased;position:relative}
.capa{position:absolute;inset:0;display:grid;place-items:center}
.capa svg{width:560px;height:560px}
.c{position:absolute;left:84px;right:84px;top:50%;transform:translateY(-54%)}
.k{display:inline-block;font-size:34px;font-weight:700;color:#c6f432;letter-spacing:.02em}
h1{font-size:71px;font-weight:800;line-height:1.28;letter-spacing:-.025em;word-spacing:.04em;margin-top:20px;text-wrap:balance}
.hl{background:#c6f432;color:#0e0e10;padding:0 .14em;border-radius:.13em;-webkit-box-decoration-break:clone;box-decoration-break:clone}
p.t{font-size:46px;line-height:1.36;color:#cfcfd4;margin-top:36px;text-wrap:pretty}
p.t b{color:#f5f3ee}
ul{list-style:none;margin-top:46px;display:grid;gap:26px}
li{display:flex;gap:26px;align-items:center;background:#17171b;border:2px solid #3a3a42;border-radius:26px;padding:30px 34px;font-size:43px;font-weight:600;line-height:1.24;text-wrap:balance}
li i{flex:none;width:60px;height:60px;border-radius:50%;background:#c6f432;color:#0e0e10;display:grid;place-items:center;font-style:normal;font-weight:800;font-size:36px}
li small{display:block;font-size:35px;font-weight:500;color:#a9a9b0;margin-top:6px}
.preco{margin-top:44px;background:#f5f3ee;color:#0e0e10;border-radius:30px;padding:40px 44px}
.preco b{font-size:104px;font-weight:800;letter-spacing:-.03em;word-spacing:.06em;line-height:1.05}
.preco b span{font-size:46px;font-weight:700;letter-spacing:0}
.preco div{font-size:40px;color:#4c4c53;margin-top:8px}
.cta{margin-top:46px;font-size:48px;font-weight:700}
.rod{position:absolute;left:84px;bottom:262px}
"""
I = {  # ícones das capas, traço verde-limão
    "comece": '<svg viewBox="0 0 100 100"><rect x="6" y="27" width="13" height="46" rx="4" fill="#f5f3ee" opacity=".35"/><rect x="25" y="27" width="13" height="46" rx="4" fill="#f5f3ee" opacity=".6"/><rect x="44" y="27" width="13" height="46" rx="4" fill="#f5f3ee" opacity=".85"/><path d="M62 27h14l20 23-20 23H62l20-23z" fill="#c6f432"/></svg>',
    "diagnostico": '<svg viewBox="0 0 100 100" fill="none" stroke="#c6f432" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="43" cy="43" r="28"/><path d="M64 64l24 24"/><path d="M30 44h7l5-11 6 20 4-9h6" stroke="#f5f3ee" stroke-width="5"/></svg>',
    "auditoria": '<svg viewBox="0 0 100 100" fill="none" stroke="#c6f432" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"><rect x="20" y="20" width="60" height="68" rx="9"/><path d="M38 14h24v13H38z" fill="#0e0e10"/><path d="M33 46l5 5 9-10M33 67l5 5 9-10"/><path d="M56 48h12M56 69h12" stroke="#f5f3ee"/></svg>',
    "planos": '<svg viewBox="0 0 100 100" fill="none" stroke="#c6f432" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"><path d="M14 18h34l38 38a7 7 0 0 1 0 10L64 88a7 7 0 0 1-10 0L14 50z"/><circle cx="34" cy="38" r="6" stroke="#f5f3ee"/></svg>',
    "duvidas": '<svg viewBox="0 0 100 100" fill="none" stroke="#c6f432" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"><path d="M14 22a8 8 0 0 1 8-8h56a8 8 0 0 1 8 8v40a8 8 0 0 1-8 8H48L30 87V70h-8a8 8 0 0 1-8-8z"/><path d="M40 34a10 10 0 1 1 14 9c-3 1.500-4 3-4 6" stroke="#f5f3ee"/><circle cx="50" cy="59" r="1.500" fill="#f5f3ee" stroke="#f5f3ee" stroke-width="5"/></svg>',
}


def li(*itens):
    return "<ul>" + "".join(f'<li><i>{a}</i><div>{b}</div></li>' for a, b in itens) + "</ul>"


def st(k, h, corpo, cta=""):
    h = h.replace(' <span class="hl">', '<br><span class="hl">', 1)
    return f'<div class="c"><span class="k">{k}</span><h1>{h}</h1>{corpo}' + (f'<div class="cta">{cta}</div>' if cta else "") + f'</div><div class="rod">{LOGO}</div>'


AUD = 'Mande <span class="hl">AUDITORIA</span> no direct'
BIO = '<span class="hl">Link na bio</span>'
DESTAQUES = {
    "1-comece": ("comece", [
        st("COMECE AQUI", 'Você paga pelo clique. <span class="hl">Sua página precisa vender.</span>',
           '<p class="t">A loadingconvert redesenha <b>páginas de produto e landing pages</b> com base nos dados da sua loja.</p>'
           '<p class="t">Diagnóstico, texto, design e código <b>no mesmo time</b>.</p>'),
        st("COMO FUNCIONA", 'Três etapas, <span class="hl">do diagnóstico ao código</span>',
           li(("1", "Encontrar o que trava a venda<small>analytics, gravações e dados de venda</small>"),
              ("2", "Construir a página nova<small>cerca de 15 dias úteis</small>"),
              ("3", "Publicar com tudo medido<small>GA4, Pixel e Clarity configurados</small>"))),
        st("GARANTIA", 'Não aprovou o layout? <span class="hl">100% da entrada de volta.</span>',
           '<p class="t">Você aprova o layout <b>antes do código</b>. Se não aprovar, devolvemos 100% da entrada. <b>Está no contrato.</b></p>'),
    ]),
    "2-diagnostico": ("diagnostico", [
        st("DIAGNÓSTICO GRÁTIS", 'O que trava as vendas <span class="hl">da sua página?</span>',
           li(("1", "Cole o link da sua página de produto"), ("2", "Espere cerca de 1 minuto"), ("3", "Receba uma nota e 3 vazamentos<small>sem cadastro</small>")), BIO),
        st("DIAGNÓSTICO GRÁTIS", '5 dúvidas que <span class="hl">a ferramenta confere</span>',
           li(("✓", "Quanto fica a parcela?"), ("✓", "Quanto é o frete?"), ("✓", "Quando chega?"), ("✓", "E se eu não gostar?"), ("✓", "Quem comprou gostou?"))),
    ]),
    "3-auditoria": ("auditoria", [
        st("AUDITORIA GRÁTIS", '30 minutos <span class="hl">olhando a sua página</span>',
           li(("✓", "Sua loja analisada ao vivo"), ("✓", "Ajustes em ordem de prioridade"), ("✓", "O diagnóstico é seu, contratando ou não"))),
        st("AUDITORIA GRÁTIS", 'Como <span class="hl">pedir a sua</span>',
           li(("1", "Mande AUDITORIA no direct"), ("2", "Envie o link da sua loja"), ("3", "A gente marca a chamada")), AUD),
    ]),
    "4-planos": ("planos", [
        st("PLANOS", 'Página que <span class="hl">Converte</span>',
           '<div class="preco"><b>R$ 4.997</b><div>pagamento único, ou 6x no cartão<br>5% off no Pix</div></div>'
           + li(("✓", "Auditoria de CRO"), ("✓", "Texto e design sob medida"), ("✓", "Desenvolvimento na sua plataforma"), ("✓", "Medição configurada"))),
        st("PLANOS", 'Sprint <span class="hl">de Ajustes</span>',
           '<div class="preco"><b>R$ 180 <span>/ hora</span></b><div>ou pacote de 10h por R$ 1.590</div></div>'
           + li(("✓", "Correções pontuais de conversão"), ("✓", "Configuração de testes A/B"), ("✓", "Pague só pelo que usar"))),
        st("PLANOS", 'Time de <span class="hl">Conversão</span>',
           '<div class="preco"><b>R$ 7.900 <span>/ mês</span></b><div>a partir de · contrato mínimo de 3 meses</div></div>'
           + li(("✓", "Auditoria do funil inteiro"), ("✓", "Várias páginas e testes A/B contínuos"), ("✓", "Relatório mensal de resultados"))),
    ]),
    "5-duvidas": ("duvidas", [
        st("DÚVIDAS", 'Quanto tempo <span class="hl">leva?</span>',
           '<p class="t">Uma página costuma ficar pronta em <b>cerca de 15 dias úteis</b>, depois da auditoria e do envio dos materiais.</p>'),
        st("DÚVIDAS", 'Funciona na <span class="hl">minha plataforma?</span>',
           li(("✓", "Shopify"), ("✓", "Nuvemshop"), ("✓", "Yampi"), ("✓", "Tray"), ("✓", "VTEX")) + '<p class="t">Usa outra? Conte na chamada e avaliamos.</p>'),
        st("DÚVIDAS", 'Vocês substituem <span class="hl">minha agência de tráfego?</span>',
           '<p class="t"><b>Não.</b> A gente trabalha junto com ela: ela traz o clique, e a gente faz esse clique virar venda.</p>'),
        st("DÚVIDAS", 'O que preciso <span class="hl">para começar?</span>',
           li(("1", "Acesso ao Google Analytics"), ("2", "Acesso à plataforma da loja"), ("3", "Microsoft Clarity<small>é gratuito, e a gente instala</small>")), AUD),
    ]),
}


def main():
    OUT.mkdir(exist_ok=True)
    TMP.mkdir(exist_ok=True)
    capas, stories = [], []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)

        def foto(corpo, nome):
            f = TMP / "p.html"
            f.write_text('<!doctype html><html lang="pt-BR"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700;800&display=block">'
                         f"<style>{CSS}</style><body>{corpo}</body></html>", encoding="utf-8")
            pg.goto(f.as_uri(), wait_until="networkidle")
            pg.evaluate("Promise.all([400, 600, 700, 800].map((w) => document.fonts.load(w + ' 80px \"Inter Tight\"'))).then(() => document.fonts.ready).then(() => 1)")
            assert pg.evaluate("document.fonts.check('800 80px \"Inter Tight\"')"), "fonte não carregou"
            m = pg.evaluate("""() => { const c = document.querySelector('.c'), r = document.querySelector('.rod'); if (!c) return null;
                return [c.getBoundingClientRect().bottom, r.getBoundingClientRect().top, document.body.scrollWidth, c.getBoundingClientRect().top]; }""")
            assert not m or (m[0] <= m[1] - 24 and m[2] <= 1080 and m[3] >= 250), (nome, m)
            pg.screenshot(path=str(TMP / "p.png"))
            im = Image.open(TMP / "p.png").convert("RGB")
            im.save(OUT / nome, quality=93)
            return im

        for chave, (icone, itens) in DESTAQUES.items():
            capas.append(foto(f'<div class="capa">{I[icone]}</div>', f"{chave}-capa.jpg"))
            for n, corpo in enumerate(itens, 1):
                stories.append(foto(corpo, f"{chave}-{n}.jpg"))
        b.close()
    folha = Image.new("RGB", (7 * 260, 250 + 2 * 455), "#777")
    for i, im in enumerate(capas):  # como aparece no perfil: círculo no centro
        q = im.crop((0, 420, 1080, 1500)).resize((210, 210))
        msk = Image.new("L", (210, 210), 0)
        ImageDraw.Draw(msk).ellipse((0, 0, 209, 209), fill=255)
        folha.paste(q, (60 + i * 350, 20), msk)
    for i, im in enumerate(stories):
        folha.paste(im.resize((250, 444)), ((i % 7) * 260 + 5, 250 + (i // 7) * 455))
    folha.save(TMP / "folha.jpg", quality=90)
    print(len(capas), "capas,", len(stories), "stories")


if __name__ == "__main__":
    main()
