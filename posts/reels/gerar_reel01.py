"""Gera o Reel 01 da loadingconvert (CRO antes de mais anúncio).

Uso:
  python gerar_reel01.py previa   -> quadros-chave em reel01/previa/ e folha de contato
  python gerar_reel01.py video    -> out/reel-01.mp4, out/reel-01-capa.jpg

Entrada: narracao/cena-01.wav … cena-14.wav (voz Ludo, Gemini 3.8 Flash TTS, Google AI Studio).
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
NARR = AQUI / "narracao"
PASTA = AQUI / "reel01"
OUT = AQUI / "out"
LOGO = AQUI.parent.parent / "logo.svg"
FPS = 30
LEAD = 0.5        # respiro antes da primeira fala
GAP = 0.4         # respiro entre cenas
HOLD_FINAL = 2.6  # chamada final fica na tela depois da fala

TEXTOS = [
    "Antes de colocar mais dinheiro em anúncio, olhe para a sua página.",
    "Quase todo mundo que chega pelo anúncio vai embora sem comprar.",
    "É aí que entra o CRO: a otimização da taxa de conversão.",
    "Em vez de comprar mais tráfego, você faz o tráfego que já paga vender mais.",
    "A conta é simples: visitas, vezes conversão, vezes ticket médio.",
    "Exemplo: dez mil visitas, um por cento de conversão, ticket de cento e cinquenta reais. Quinze mil reais por mês.",
    "Se a conversão sobe para um e meio por cento, com o mesmo anúncio, vira vinte e dois mil e quinhentos.",
    "Com anúncio, para vender mais, você paga mais. Com CRO, o ganho vem da página que você já tem.",
    "Primeiro, descubra onde o cliente desiste.",
    "E corrija primeiro o maior vazamento.",
    "Os ajustes mais rápidos: parcelas e Pix perto do preço, frete pelo CEP na página, avaliações perto do botão e botão de compra sempre à vista.",
    "Depois, teste. Não chute. Fique com a versão que vende mais.",
    "Primeiro feche os vazamentos. Depois aumente o anúncio.",
    "Quer saber onde a sua página perde vendas? Mande AUDITORIA no direct que a gente analisa de graça.",
]
# Legenda: "|" marca onde o trecho quebra na tela (o texto falado é o mesmo).
LEGENDAS = [
    "Antes de colocar mais dinheiro em anúncio, | olhe para a sua página.",
    "Quase todo mundo | que chega pelo anúncio | vai embora sem comprar.",
    "É aí que entra o CRO: | a otimização da taxa de conversão.",
    "Em vez de comprar mais tráfego, | você faz o tráfego que já paga | vender mais.",
    "A conta é simples: | visitas, vezes conversão, | vezes ticket médio.",
    "Exemplo: dez mil visitas, | um por cento de conversão, | ticket de cento e cinquenta reais. | Quinze mil reais por mês.",
    "Se a conversão sobe | para um e meio por cento, | com o mesmo anúncio, | vira vinte e dois mil e quinhentos.",
    "Com anúncio, para vender mais, | você paga mais. | Com CRO, o ganho vem | da página que você já tem.",
    "Primeiro, descubra | onde o cliente desiste.",
    "E corrija primeiro | o maior vazamento.",
    "Os ajustes mais rápidos: | parcelas e Pix perto do preço, | frete pelo CEP na página, | avaliações perto do botão | e botão de compra sempre à vista.",
    "Depois, teste. Não chute. | Fique com a versão | que vende mais.",
    "Primeiro feche os vazamentos. | Depois aumente o anúncio.",
    "Quer saber onde | a sua página perde vendas? | Mande AUDITORIA no direct | que a gente analisa de graça.",
]
# [texto] = destaque em verde-limão. Cena 8 troca de título na segunda frase.
TITULOS = [
    ["Antes de pôr mais dinheiro em [anúncio]"],
    ["A maioria das visitas [sai sem comprar]"],
    ["[CRO] = otimização da taxa de conversão"],
    ["Venda mais para [quem já chega]"],
    ["Faturamento = visitas × [conversão] × ticket"],
    ["Exemplo: [R$ 15 mil] por mês"],
    ["Conversão em [1,5%]: mesmo tráfego, mais vendas"],
    ["Anúncio: [pague mais] para vender mais", "CRO: [mesma verba], mais vendas"],
    ["Descubra onde o cliente [desiste]"],
    ["Corrija primeiro o [maior vazamento]"],
    ["Ajustes [rápidos]"],
    ["Teste. [Não chute.]"],
    ["Feche os vazamentos. [Depois, escale.]"],
    ["Quer saber onde sua página [perde vendas]?"],
]


def html_titulo(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;")
    return re.sub(r"\[([^\]]+)\]", r'<span class="hl">\1</span>', t)


def duracao(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True, check=True).stdout)


def pausas_e_volume(f):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(f), "-af", "silencedetect=n=-40dB:d=0.18,ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    ini = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    fim = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    return list(zip(ini, fim)), lufs


def tempos_palavras(texto, dur, pausas):
    """Distribui as palavras pela fala: peso por letras, pausas reais encaixadas nas pontuações mais próximas."""
    palavras = texto.split()
    peso = []
    for w in palavras:
        p = len(re.sub(r"[^\wÀ-ÿ]", "", w)) + 1.2
        if w[-1] in ",:":
            p += 1.5
        if w[-1] in ".?!":
            p += 2.5
        peso.append(p)
    internas = [(a, b) for a, b in pausas if a > 0.08 and b < dur - 0.08]
    # estimativa inicial (sem pausas)
    tot = sum(peso)
    acum, est = 0.0, []
    for p in peso:
        acum += p
        est.append(dur * acum / tot)  # fim estimado de cada palavra
    fronteiras = [i for i, w in enumerate(palavras[:-1]) if w[-1] in ",.:?!"]
    usados, cortes = set(), []
    for a, b in internas:
        meio = (a + b) / 2
        cand = [i for i in fronteiras if i not in usados and (not cortes or i > cortes[-1][0])]
        if not cand:
            continue
        i = min(cand, key=lambda k: abs(est[k] - meio))
        usados.add(i)
        cortes.append((i, a, b))
    # trechos de fala entre os cortes
    trechos, ini_w, ini_t = [], 0, 0.0
    for i, a, b in cortes:
        trechos.append((ini_w, i, ini_t, a))
        ini_w, ini_t = i + 1, b
    trechos.append((ini_w, len(palavras) - 1, ini_t, dur))
    saida = []
    for w0, w1, t0, t1 in trechos:
        ps = peso[w0:w1 + 1]
        soma = sum(ps)
        cur = t0
        for k, p in enumerate(ps):
            d = (t1 - t0) * p / soma
            saida.append({"w": palavras[w0 + k], "t0": round(cur, 3), "t1": round(cur + d, 3)})
            cur += d
    return saida


def blocos(i, palavras):
    """Trechos da legenda a partir das marcas "|"; confere que o texto é igual ao falado."""
    partes = [x.split() for x in LEGENDAS[i].split("|")]
    assert [w for x in partes for w in x] == [w["w"] for w in palavras], f"legenda da cena {i + 1} difere da fala"
    ch, cur = [], 0
    for x in partes:
        ch.append([cur, cur + len(x) - 1])
        cur += len(x)
    return ch


def montar():
    cenas, ganhos, t = [], [], 0.0
    arquivos = [NARR / f"cena-{i + 1:02d}.wav" for i in range(len(TEXTOS))]
    for i, (f, texto) in enumerate(zip(arquivos, TEXTOS)):
        dur = duracao(f)
        pausas, lufs = pausas_e_volume(f)
        aoff = LEAD if i == 0 else 0.0
        ws = tempos_palavras(texto, dur, pausas)
        for w in ws:
            w["t0"] = round(w["t0"] + aoff, 3)
            w["t1"] = round(w["t1"] + aoff, 3)
        tit = [[0.0, html_titulo(TITULOS[i][0])]]
        if len(TITULOS[i]) > 1:  # segunda frase: segundo "Com"
            seg = [w for w in ws if w["w"].startswith("Com")][1]
            tit.append([round(seg["t0"] - 0.1, 3), html_titulo(TITULOS[i][1])])
        cenas.append({"n": i + 1, "start": round(t, 3), "aoff": aoff, "audio": dur, "titles": tit, "words": ws, "chunks": blocos(i, ws)})
        ganhos.append(-19.0 - lufs)
        t += aoff + dur + (GAP if i < len(TEXTOS) - 1 else HOLD_FINAL)
    total = round(t, 3)
    tl = {"fps": FPS, "total": total, "scenes": cenas}
    (PASTA / "timeline.js").write_text("window.TL = " + json.dumps(tl, ensure_ascii=False) + ";\n", encoding="utf-8")
    logo = LOGO.read_text(encoding="utf-8").replace('role="img"', 'width="420" height="97" role="img"')
    html = (PASTA / "reel_template.html").read_text(encoding="utf-8").replace("{{LOGO}}", logo)
    (PASTA / "reel.html").write_text(html, encoding="utf-8")
    return tl, arquivos, ganhos


def audio(tl, arquivos, ganhos, destino):
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    for f in arquivos:
        cmd += ["-i", str(f)]
    filtros = []
    for i, (sc, g) in enumerate(zip(tl["scenes"], ganhos)):
        ms = int(round((sc["start"] + sc["aoff"]) * 1000))
        filtros.append(f"[{i}:a]aresample=48000,volume={g:.2f}dB,adelay={ms}:all=1[a{i}]")
    entradas = "".join(f"[a{i}]" for i in range(len(arquivos)))
    filtros.append(f"{entradas}amix=inputs={len(arquivos)}:normalize=0:dropout_transition=0,apad=whole_dur={tl['total']},"
                   f"atrim=0:{tl['total']},loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[out]")
    cmd += ["-filter_complex", ";".join(filtros), "-map", "[out]", "-ac", "2", str(destino)]
    subprocess.run(cmd, check=True)


def abrir(p):
    b = p.chromium.launch(channel="msedge")
    pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    pg.goto((PASTA / "reel.html").as_uri(), wait_until="networkidle")
    pg.evaluate("document.fonts.ready")
    ok = pg.evaluate("document.fonts.check('800 68px \"Inter Tight\"') && document.fonts.check('600 46px \"Inter Tight\"')")
    assert ok, "fonte Inter Tight não carregou"
    return b, pg


def previa(tl):
    destino = PASTA / "previa"
    destino.mkdir(exist_ok=True)
    tempos = []
    for sc in tl["scenes"]:
        fim = sc["start"] + sc["aoff"] + sc["audio"]
        tempos.append(round(fim - 0.15, 2))
    with sync_playwright() as p:
        b, pg = abrir(p)
        ims = []
        for i, t in enumerate(tempos):
            pg.evaluate(f"render({t})")
            f = destino / f"cena-{i + 1:02d}.png"
            pg.screenshot(path=str(f))
            ims.append(Image.open(f).convert("RGB").resize((270, 480)))
        b.close()
    folha = Image.new("RGB", (7 * 280, 2 * 490), "#555")
    for i, im in enumerate(ims):
        folha.paste(im, ((i % 7) * 280 + 5, (i // 7) * 490 + 5))
    folha.save(destino / "folha.jpg", quality=88)
    print("prévia:", destino / "folha.jpg")


def video(tl, arquivos, ganhos):
    OUT.mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="reel01-"))
    wav = tmp / "audio.wav"
    audio(tl, arquivos, ganhos, wav)
    n = int(round(tl["total"] * FPS))
    with sync_playwright() as p:
        b, pg = abrir(p)
        for i in range(n):
            pg.evaluate(f"render({i / FPS})")
            pg.screenshot(path=str(tmp / f"q{i:05d}.png"))
            if i % 300 == 0:
                print(f"quadro {i}/{n}", flush=True)
        # capa: gancho da cena 1 completo, sem a legenda da fala
        sc = tl["scenes"][0]
        pg.evaluate(f"render({sc['start'] + sc['aoff'] + sc['audio'] - 0.1}); document.getElementById('legenda').style.opacity = 0")
        pg.screenshot(path=str(tmp / "capa.png"))
        b.close()
    mp4 = OUT / "reel-01.mp4"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-framerate", str(FPS), "-i", str(tmp / "q%05d.png"),
                    "-i", str(wav), "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-tune", "animation", "-x264-params", "aq-mode=3", "-pix_fmt", "yuv420p",
                    "-profile:v", "high", "-level", "4.1", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", str(mp4)], check=True)
    Image.open(tmp / "capa.png").convert("RGB").save(OUT / "reel-01-capa.jpg", quality=92)
    shutil.rmtree(tmp, ignore_errors=True)
    print("vídeo:", mp4, f"{tl['total']:.2f}s", f"{n} quadros")


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "previa"
    tl, arquivos, ganhos = montar()
    print(f"duração total: {tl['total']:.2f}s")
    if modo == "previa":
        previa(tl)
    else:
        video(tl, arquivos, ganhos)
