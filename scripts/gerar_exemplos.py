"""Gera as imagens de exemplo do diagnóstico (loja fictícia "Loja Exemplo").

Uso: python scripts/gerar_exemplos.py
Saída: diagnostico/exemplos/<id>.jpg (360 px de largura, renderizado em 2x)
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent.parent / "diagnostico" / "exemplos"
OUT.mkdir(parents=True, exist_ok=True)

POTE = """<svg viewBox="0 0 120 140" width="{w}" height="{h}"><rect x="25" y="30" width="70" height="100" rx="14" fill="#2B2B33"/>
<rect x="30" y="16" width="60" height="20" rx="6" fill="#C9A227"/><rect x="25" y="58" width="70" height="42" fill="#F2EEE6"/>
<text x="60" y="77" font-size="13" text-anchor="middle" font-weight="800" fill="#2B2B33" font-family="Arial">WHEY</text>
<text x="60" y="91" font-size="7.5" text-anchor="middle" fill="#2B2B33" font-family="Arial">ISOLADO 900g</text></svg>"""

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:360px;background:#fff;font-family:'Inter',Arial,sans-serif;color:#1A1A1F;-webkit-font-smoothing:antialiased}
.tela{padding:16px}
.hl{outline:3px solid #9BD10F;outline-offset:4px;border-radius:8px}
.tag{display:inline-block;background:#9BD10F;color:#0E0E10;font-size:10px;font-weight:800;padding:2px 7px;border-radius:99px;margin-left:6px;vertical-align:middle;letter-spacing:.03em}
.topo{display:flex;align-items:center;justify-content:space-between;padding:12px 16px;border-bottom:1px solid #EEE;font-weight:800;font-size:15px}
.produto{display:flex;gap:12px;align-items:center}
.foto{background:#F5F3EE;border-radius:12px;display:grid;place-items:center;flex:none}
.nome{font-size:16px;font-weight:700;line-height:1.25}
.mut{color:#6B6B75;font-size:12.5px}
.preco{font-size:26px;font-weight:800;letter-spacing:-.02em;margin-top:4px}
.de{color:#8A8A93;text-decoration:line-through;font-size:13px}
.parc{font-size:14px;margin-top:2px}
.pix{display:inline-flex;align-items:center;gap:6px;margin-top:8px;font-size:14px;font-weight:700;color:#0F7B5F}
.pix b{background:#0F7B5F;color:#fff;font-size:11px;padding:2px 6px;border-radius:6px}
.btn{display:block;text-align:center;background:#0E7C3A;color:#fff;font-weight:800;font-size:16px;padding:14px;border-radius:10px;letter-spacing:.02em}
.btn2{display:block;text-align:center;border:2px solid #0E7C3A;color:#0E7C3A;font-weight:700;font-size:14px;padding:10px;border-radius:10px;margin-top:8px}
.estrelas{color:#F5A623;font-size:15px;letter-spacing:1px}
.selos{display:grid;gap:8px;margin-top:12px}
.selo{display:flex;align-items:center;gap:10px;font-size:13.5px;background:#F7F7F9;border-radius:10px;padding:10px 12px}
.ico{width:28px;height:28px;border-radius:50%;display:grid;place-items:center;font-size:15px;flex:none}
.card{border:1px solid #E6E6EA;border-radius:12px;padding:12px}
input{width:100%;border:1.5px solid #CFCFD6;border-radius:8px;padding:10px;font:inherit;font-size:14px}
.linha{display:flex;justify-content:space-between;font-size:13.5px;padding:8px 0;border-bottom:1px solid #F0F0F3}
.faq-q{display:flex;justify-content:space-between;font-weight:700;font-size:14px;padding:11px 0;border-bottom:1px solid #EEE}
.serp{font-family:Arial,sans-serif;padding:16px}
.serp .url{font-size:12px;color:#3C4043}
.serp .t{font-size:18px;color:#1A0DAB;margin:4px 0;line-height:1.3}
.serp .d{font-size:13px;color:#4D5156;line-height:1.45}
"""

def pagina(corpo, largura=360):
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=block" rel="stylesheet">
<style>{CSS}</style></head><body style="width:{largura}px">{corpo}</body></html>"""

TOPO = '<div class="topo"><span>Loja Exemplo</span><span style="font-weight:400;font-size:20px">☰</span></div>'
PRODUTO = f'<div class="produto"><div class="foto" style="width:92px;height:104px">{POTE.format(w=70, h=82)}</div><div><p class="nome">Whey Protein Isolado 900g · Chocolate</p><p class="mut" style="margin-top:4px">Marca Exemplo</p></div></div>'

EXEMPLOS = {
    "preco": f"""{TOPO}<div class="tela">{PRODUTO}
      <div class="hl" style="margin-top:14px;padding:4px 6px"><p class="de">R$ 239,90</p><p class="preco">R$ 199,90 <span class="tag">PREÇO À VISTA</span></p></div>
      <a class="btn" style="margin-top:14px">COMPRAR AGORA</a></div>""",
    "parcelas": f"""{TOPO}<div class="tela">{PRODUTO}
      <p class="preco" style="margin-top:14px">R$ 199,90</p>
      <p class="parc hl" style="padding:4px 6px;margin-top:6px">ou <b>10x de R$ 19,99 sem juros</b> <span class="tag">PARCELA</span></p>
      <a class="btn" style="margin-top:14px">COMPRAR AGORA</a></div>""",
    "pix": f"""{TOPO}<div class="tela">{PRODUTO}
      <p class="preco" style="margin-top:14px">R$ 199,90</p><p class="parc">ou 10x de R$ 19,99 sem juros</p>
      <div class="hl" style="display:inline-block;padding:2px 6px;margin-top:6px"><span class="pix">◆ R$ 189,90 no Pix <b>-5%</b></span></div>
      <a class="btn" style="margin-top:14px">COMPRAR AGORA</a></div>""",
    "botao": f"""{TOPO}<div class="tela">{PRODUTO}
      <p class="preco" style="margin-top:14px">R$ 199,90</p><p class="parc">ou 10x de R$ 19,99 sem juros</p>
      <p class="mut" style="margin-top:14px">Sabor</p><div style="display:flex;gap:8px;margin-top:6px"><span class="card" style="padding:6px 10px;border-color:#1A1A1F;font-size:13px">Chocolate</span><span class="card" style="padding:6px 10px;font-size:13px">Baunilha</span><span class="card" style="padding:6px 10px;font-size:13px">Morango</span></div></div>
      <div style="position:relative;margin-top:18px;border-top:1px solid #EEE;padding:12px 16px;box-shadow:0 -6px 16px rgba(0,0,0,.06)">
      <a class="btn hl">COMPRAR AGORA</a><p class="mut" style="text-align:center;margin-top:6px">Botão fixo no rodapé da tela do celular</p></div>""",
    "avaliacoes": f"""{TOPO}<div class="tela">{PRODUTO}
      <div class="hl" style="padding:4px 6px;margin-top:12px;display:inline-block"><span class="estrelas">★★★★★</span> <b>4,8</b> <span class="mut">(1.243 avaliações)</span></div>
      <p class="preco" style="margin-top:8px">R$ 199,90</p>
      <div class="card" style="margin-top:14px"><div style="display:flex;gap:10px;align-items:center">
        <div class="ico" style="background:#E8D5C4;width:34px;height:34px;font-weight:800;color:#7A4F2E">A</div>
        <div><b style="font-size:13.5px">Ana · Curitiba/PR</b><div class="estrelas" style="font-size:12px">★★★★★</div></div><span class="mut" style="margin-left:auto;font-size:11px">Compra verificada</span></div>
        <p style="font-size:13.5px;margin-top:8px">“Chegou em 2 dias e o sabor é ótimo, dissolve fácil.”</p>
        <div style="display:flex;gap:6px;margin-top:8px"><div class="foto" style="width:56px;height:56px">{POTE.format(w=38, h=44)}</div><div class="foto" style="width:56px;height:56px;background:#EFE7DA">🥤</div></div></div></div>""",
    "troca": f"""{TOPO}<div class="tela">{PRODUTO}<p class="preco" style="margin-top:12px">R$ 199,90</p>
      <a class="btn" style="margin-top:12px">COMPRAR AGORA</a>
      <div class="selos hl" style="padding:4px"><div class="selo"><span class="ico" style="background:#E3F4EA">↺</span><span><b>Troca grátis em até 30 dias</b><br><span class="mut">Sem burocracia, pelo site</span></span></div>
      <div class="selo"><span class="ico" style="background:#E7EEFB">✓</span><span><b>Garantia de 12 meses</b><br><span class="mut">Direto com a loja</span></span></div></div></div>""",
    "seguranca": f"""{TOPO}<div class="tela"><a class="btn">COMPRAR AGORA</a>
      <div class="selos hl" style="padding:4px"><div class="selo"><span class="ico" style="background:#E3F4EA">🔒</span><span><b>Compra 100% segura</b><br><span class="mut">Site protegido com certificado SSL</span></span></div>
      <div class="selo"><span class="ico" style="background:#FFF4D6">★</span><span><b>Reputação ótima no Reclame Aqui</b><br><span class="mut">Nota 9,1 · 98% das reclamações respondidas</span></span></div>
      <div class="selo"><span class="ico" style="background:#F0ECFB">⌂</span><span><b>Loja com CNPJ e endereço</b><br><span class="mut">Veja no rodapé</span></span></div></div></div>""",
    "cnpj": """<div style="background:#16161A;color:#D8D6D0;padding:18px 16px;font-size:12.5px;line-height:1.6">
      <p style="font-weight:800;color:#fff;font-size:15px">Loja Exemplo</p>
      <p style="margin-top:6px">Atendimento: (11) 4000-0000 · contato@lojaexemplo.com.br</p>
      <div class="hl" style="margin-top:10px;padding:6px 8px;outline-color:#9BD10F"><p>Loja Exemplo Comércio de Suplementos LTDA</p><p>CNPJ 00.000.000/0001-00</p><p>Rua Exemplo, 100 · Pinheiros · São Paulo/SP · 05400-000</p></div>
      <p style="margin-top:10px;color:#8A8A93">Rodapé do site</p></div>""",
    "cep": f"""{TOPO}<div class="tela"><p class="preco">R$ 199,90</p><p class="parc">ou 10x de R$ 19,99 sem juros</p>
      <div class="card hl" style="margin-top:14px"><p style="font-weight:700;font-size:14px">Calcular frete e prazo</p>
      <div style="display:flex;gap:8px;margin-top:8px"><input value="01310-100"><span class="btn" style="padding:10px 14px;font-size:14px">OK</span></div>
      <div style="margin-top:8px"><div class="linha"><span>Sedex · chega em 2 dias úteis</span><b>R$ 24,90</b></div><div class="linha"><span>PAC · chega em 6 dias úteis</span><b>R$ 14,90</b></div><div class="linha" style="border:0"><span>Retirar na loja · amanhã</span><b style="color:#0E7C3A">Grátis</b></div></div></div></div>""",
    "prazo": f"""{TOPO}<div class="tela">{PRODUTO}<p class="preco" style="margin-top:12px">R$ 199,90</p>
      <div class="selo hl" style="margin-top:12px"><span class="ico" style="background:#E3F4EA">🚚</span><span><b>Receba até quinta-feira, 5/12</b><br><span class="mut">se comprar nas próximas 3 horas · São Paulo/SP</span></span></div>
      <a class="btn" style="margin-top:12px">COMPRAR AGORA</a></div>""",
    "frete": f"""<div class="hl" style="background:#0E7C3A;color:#fff;text-align:center;font-weight:700;font-size:13px;padding:9px;border-radius:0;outline-offset:-3px">Frete grátis acima de R$ 299 para todo o Brasil</div>{TOPO}
      <div class="tela">{PRODUTO}<p class="preco" style="margin-top:12px">R$ 199,90</p><p class="mut" style="margin-top:6px">Faltam R$ 99,10 para ganhar frete grátis</p></div>""",
    "faq": """<div class="tela"><p style="font-weight:800;font-size:17px">Perguntas frequentes</p>
      <div class="hl" style="margin-top:8px;padding:0 6px">
      <div class="faq-q"><span>Qual o prazo de entrega?</span><span>−</span></div>
      <p style="font-size:13.5px;color:#4D4D57;padding:8px 0 10px;border-bottom:1px solid #EEE">Para capitais, de 2 a 4 dias úteis. Calcule o prazo exato com o seu CEP acima.</p>
      <div class="faq-q"><span>Posso trocar se não gostar do sabor?</span><span>+</span></div>
      <div class="faq-q"><span>Tem lactose?</span><span>+</span></div>
      <div class="faq-q" style="border:0"><span>Quantas doses vêm no pote?</span><span>+</span></div></div></div>""",
    "whatsapp": f"""{TOPO}<div class="tela" style="position:relative;height:300px">{PRODUTO}<p class="preco" style="margin-top:12px">R$ 199,90</p>
      <p class="mut" style="margin-top:8px">Descrição do produto…</p>
      <div style="position:absolute;right:16px;bottom:16px;display:flex;align-items:center;gap:8px">
      <span style="background:#fff;border:1px solid #E6E6EA;border-radius:10px;padding:8px 10px;font-size:12.5px;box-shadow:0 4px 12px rgba(0,0,0,.1)">Dúvida sobre este produto?<br><b>Fale com a gente</b></span>
      <span class="hl" style="width:54px;height:54px;border-radius:50%;background:#25D366;display:grid;place-items:center;color:#fff;font-size:26px;outline-offset:3px;border-radius:50%">✆</span></div></div>""",
    "descricao": """<div class="tela"><p style="font-weight:800;font-size:17px">Sobre o produto</p>
      <div class="hl" style="margin-top:8px;padding:6px 8px;font-size:13.5px;line-height:1.5">
      <p><b>Para quem é:</b> quem treina e quer bater a meta de proteína sem excesso de carboidrato.</p>
      <p style="margin-top:8px"><b>Benefícios:</b> 27 g de proteína por dose · 1 g de açúcar · fácil de dissolver.</p>
      <p style="margin-top:8px"><b>Modo de uso:</b> 1 dosador (30 g) em 200 ml de água ou leite, após o treino.</p>
      <p style="margin-top:8px"><b>Na embalagem:</b> pote de 900 g (30 doses) + dosador.</p></div></div>""",
    "title": """<div class="serp"><p class="url">lojaexemplo.com.br › whey-isolado</p>
      <p class="t hl" style="padding:2px 4px">Whey Protein Isolado 900g Chocolate | Loja Exemplo</p>
      <p class="d">Whey isolado com 27 g de proteína por dose. 10x sem juros e frete grátis acima de R$ 299.</p>
      <p class="mut" style="margin-top:10px">Como o title aparece no Google (até ~60 caracteres)</p></div>""",
    "metadesc": """<div class="serp"><p class="url">lojaexemplo.com.br › whey-isolado</p>
      <p class="t">Whey Protein Isolado 900g Chocolate | Loja Exemplo</p>
      <p class="d hl" style="padding:2px 4px">Whey isolado com 27 g de proteína por dose e 1 g de açúcar. 10x sem juros e frete grátis acima de R$ 299. Compre agora.</p>
      <p class="mut" style="margin-top:10px">A meta description é o texto abaixo do título</p></div>""",
    "schema": """<div class="serp"><p class="url">lojaexemplo.com.br › whey-isolado</p>
      <p class="t">Whey Protein Isolado 900g Chocolate | Loja Exemplo</p>
      <p class="d hl" style="padding:3px 4px;display:inline-block"><span class="estrelas" style="font-size:13px">★★★★★</span> Avaliação: 4,8 · 1.243 avaliações · <b>R$ 199,90</b> · Em estoque</p>
      <p class="d" style="margin-top:4px">Whey isolado com 27 g de proteína por dose…</p>
      <p class="mut" style="margin-top:10px">Com os dados estruturados, o Google pode mostrar estrelas, preço e estoque</p></div>""",
    "h1": f"""{TOPO}<div class="tela"><div class="foto" style="width:100%;height:170px">{POTE.format(w=120, h=140)}</div>
      <p class="nome hl" style="font-size:20px;margin-top:12px;padding:2px 6px">Whey Protein Isolado 900g · Chocolate <span class="tag">H1</span></p>
      <p class="mut" style="margin-top:6px">Um único título principal por página</p></div>""",
}


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        pg = browser.new_page(viewport={"width": 360, "height": 200}, device_scale_factor=2)
        for nome, corpo in EXEMPLOS.items():
            pg.set_content(pagina(corpo), wait_until="networkidle")
            pg.evaluate("document.fonts.ready")
            alvo = OUT / f"{nome}.jpg"
            pg.screenshot(path=str(alvo), type="jpeg", quality=82, full_page=True)
            print(f"{nome}.jpg  {alvo.stat().st_size // 1024} KB")
        browser.close()


if __name__ == "__main__":
    main()
