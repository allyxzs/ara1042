#!/usr/bin/env python3
"""Generate assets/print.png and assets/demo.gif with PIL.

Mirrors the real dark-blue wind-map UI: header with EN/PT/ES pills,
summary big numbers, clickable region bubbles over a wind field, and
the selected region record card. Deterministic, offline.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")

FUNDO = (6, 18, 31)
CARTAO = (10, 36, 60)
BORDA = (30, 74, 110)
TEXTO = (232, 244, 255)
SUAVE = (127, 179, 217)
AZUL = (56, 189, 248)
AZUL_ESCURO = (37, 99, 235)

# (nome, vento, x%, y%) — same fictional regions as the core dataset.
REGIOES = [
    ("Ponta do Farol", 10.2, 86, 16), ("Cume Ventoso", 9.8, 28, 20),
    ("Costa Serena", 9.4, 76, 34), ("Estreito Norte", 9.1, 56, 10),
    ("Ilha Brisa", 8.9, 92, 58), ("Planalto dos Ventos", 8.7, 52, 46),
    ("Chapada Alta", 8.2, 44, 30), ("Serra Azul", 7.9, 62, 64),
    ("Deserto de Sal", 7.4, 16, 50), ("Vale do Siroco", 6.8, 38, 72),
    ("Colinas Verdes", 6.3, 30, 88), ("Baia Tranquila", 5.9, 70, 84),
]


def fonte(tamanho, negrito=False):
    nomes = ["DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf"]
    for nome in nomes:
        for base in ("/usr/share/fonts/truetype/dejavu/", ""):
            try:
                return ImageFont.truetype(base + nome, tamanho)
            except OSError:
                continue
    return ImageFont.load_default()


def _turbina(d, cx, cy, r, cor=TEXTO):
    for ang in (-90, 30, 150):
        x = cx + r * math.cos(math.radians(ang))
        y = cy + r * math.sin(math.radians(ang))
        d.line([cx, cy, x, y], fill=cor, width=max(3, r // 7))
    d.line([cx, cy, cx, cy + r * 1.7], fill=cor, width=max(3, r // 7))
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=cor)


def _mapa(d, caixa, destaque, fase=0):
    x0, y0, x1, y1 = caixa
    d.rounded_rectangle(caixa, radius=18, fill=(8, 42, 71), outline=BORDA)
    for gx in range(int(x0) + 44, int(x1), 44):
        d.line([gx, y0 + 6, gx, y1 - 6], fill=(14, 54, 86))
    for gy in range(int(y0) + 44, int(y1), 44):
        d.line([x0 + 6, gy, x1 - 6, gy], fill=(14, 54, 86))
    # Wind streaks sliding with the animation phase.
    for i, frac in enumerate((0.14, 0.34, 0.54, 0.74, 0.9)):
        y = y0 + (y1 - y0) * frac
        desloc = ((fase * 90 + i * 170) % int(x1 - x0 + 160)) - 160
        sx = max(x0 + 8, x0 + desloc)
        d.line([sx, y, min(sx + 120, x1 - 8), y], fill=(64, 130, 180), width=3)
    for nome, vento, px, py in REGIOES:
        cx = x0 + (x1 - x0) * px / 100
        cy = y0 + (y1 - y0) * py / 100
        r = 26 + (vento - 5) * 3.4
        sel = nome == destaque
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                   fill=(16, 78, 130) if sel else (11, 58, 99),
                   outline=AZUL, width=4 if sel else 2)
        rotulo = f"{vento:.1f}"
        f = fonte(17, True)
        larg = d.textlength(rotulo, font=f)
        d.text((cx - larg / 2, cy - 11), rotulo, font=f, fill=TEXTO)


def _tela(destaque="Ponta do Farol", fase=0, vento_min="0.0"):
    img = Image.new("RGB", (1280, 800), FUNDO)
    d = ImageDraw.Draw(img)
    d.ellipse([880, -260, 1420, 240], fill=(11, 58, 99))
    d.rounded_rectangle([40, 34, 104, 98], radius=18, fill=AZUL_ESCURO)
    _turbina(d, 72, 60, 17)
    d.text((122, 40), "ARA 1042 · Wind Energy Atlas", font=fonte(30, True),
           fill=TEXTO)
    d.text((122, 78), "Wind regions, farms and capacity on one local map",
           font=fonte(16), fill=SUAVE)
    # Language selector pills EN / PT / ES.
    d.rounded_rectangle([1024, 40, 1240, 86], radius=23, fill=CARTAO,
                        outline=BORDA)
    for i, rotulo in enumerate(("EN", "PT", "ES")):
        x = 1036 + i * 68
        if i == 0:
            d.rounded_rectangle([x, 47, x + 60, 79], radius=16, fill=AZUL)
        d.text((x + 17, 54), rotulo, font=fonte(16, True),
               fill=(255, 255, 255) if i == 0 else SUAVE)
    # Controls bar.
    d.rounded_rectangle([40, 122, 1240, 206], radius=20, fill=CARTAO,
                        outline=BORDA)
    d.text((64, 138), "SEARCH REGION", font=fonte(13, True), fill=SUAVE)
    d.rounded_rectangle([64, 160, 440, 196], radius=10, fill=(8, 28, 48),
                        outline=BORDA)
    d.text((78, 169), "Type a region name...", font=fonte(15), fill=SUAVE)
    d.text((480, 138), f"MINIMUM MEAN WIND: {vento_min} m/s",
           font=fonte(13, True), fill=SUAVE)
    d.line([480, 180, 820, 180], fill=BORDA, width=5)
    pos = 480 + int(340 * float(vento_min) / 11)
    d.ellipse([pos - 11, 169, pos + 11, 191], fill=AZUL)
    d.text((860, 138), "SORT BY", font=fonte(13, True), fill=SUAVE)
    for i, rotulo in enumerate(("Wind", "Capacity", "Farms")):
        x = 860 + i * 128
        d.rounded_rectangle([x, 158, x + 116, 194], radius=18,
                            fill=AZUL if i == 0 else (8, 28, 48),
                            outline=BORDA)
        d.text((x + 16, 167), rotulo, font=fonte(15, True),
               fill=(255, 255, 255) if i == 0 else SUAVE)
    # Summary big numbers.
    numeros = [("12", "REGIONS"), ("106", "WIND FARMS"),
               ("13,270", "CAPACITY (MW)"), ("3,046", "TURBINES"),
               ("8.22 m/s", "MEAN WIND")]
    for i, (valor, rotulo) in enumerate(numeros):
        x = 40 + i * 244
        d.rounded_rectangle([x, 222, x + 228, 306], radius=18, fill=CARTAO,
                            outline=BORDA)
        d.text((x + 18, 238), valor, font=fonte(32, True), fill=AZUL)
        d.text((x + 18, 280), rotulo, font=fonte(12, True), fill=SUAVE)
    # Map + record card.
    d.rounded_rectangle([40, 322, 836, 756], radius=20, fill=CARTAO,
                        outline=BORDA)
    d.text((64, 338), "WIND MAP", font=fonte(14, True), fill=SUAVE)
    _mapa(d, (64, 368, 812, 700), destaque, fase)
    d.text((64, 714), "Click a region on the map to open its record card.",
           font=fonte(14), fill=SUAVE)
    d.rounded_rectangle([852, 322, 1240, 756], radius=20, fill=CARTAO,
                        outline=BORDA)
    fichas = {
        "Ponta do Farol": ("Excellent wind", "10.2 m/s", "17", "2,310 MW",
                           "505", "49%", "9,915 GWh", "NE"),
        "Cume Ventoso": ("Excellent wind", "9.8 m/s", "12", "1,640 MW",
                         "372", "47%", "6,752 GWh", "N"),
        "Costa Serena": ("Excellent wind", "9.4 m/s", "14", "1,820 MW",
                         "410", "46%", "7,334 GWh", "NE"),
        "Planalto dos Ventos": ("Good wind", "8.7 m/s", "11", "1,350 MW",
                                "320", "43%", "5,085 GWh", "E"),
    }
    classe, vento, parques, cap, turb, fator, energia, direcao = \
        fichas.get(destaque, fichas["Ponta do Farol"])
    d.text((878, 344), destaque, font=fonte(27, True), fill=TEXTO)
    d.rounded_rectangle([878, 388, 878 + 24 + d.textlength(classe, font=fonte(15, True)),
                         422], radius=17, fill=(14, 70, 110), outline=AZUL)
    d.text((890, 395), classe, font=fonte(15, True), fill=(125, 211, 252))
    linhas = [("Mean wind", vento), ("Wind farms", parques),
              ("Capacity", cap), ("Turbines", turb),
              ("Capacity factor", fator), ("Est. energy / year", energia),
              ("Prevailing direction", direcao)]
    y = 452
    for rotulo, valor in linhas:
        d.text((878, y), rotulo, font=fonte(16), fill=SUAVE)
        larg = d.textlength(valor, font=fonte(16, True))
        d.text((1214 - larg, y), valor, font=fonte(16, True), fill=TEXTO)
        d.line([878, y + 30, 1214, y + 30], fill=(24, 62, 94))
        y += 42
    return img


def main():
    os.makedirs(ASSETS, exist_ok=True)
    _tela().save(os.path.join(ASSETS, "print.png"))
    quadros = []
    destaques = ["Ponta do Farol", "Cume Ventoso", "Costa Serena",
                 "Planalto dos Ventos"]
    for i in range(16):
        destaque = destaques[(i // 4) % len(destaques)]
        vento_min = f"{(i % 8) * 0.5:.1f}" if i < 8 else f"{4.0 - (i - 8) * 0.5:.1f}"
        quadros.append(_tela(destaque, fase=i, vento_min=vento_min)
                       .resize((960, 600)))
    quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=420, loop=0)
    print("assets/print.png and assets/demo.gif written")


if __name__ == "__main__":
    main()
