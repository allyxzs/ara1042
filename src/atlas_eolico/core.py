"""Core of ARA 1042 — Wind Energy Atlas.

Maps a small, fixed, clearly fictional dataset of wind regions:
search, filter by minimum mean wind, rank, and summarize wind farms
and installed capacity. 100% offline, standard library only.

Honest limit: every region, wind figure and capacity below is invented
demonstration data. This is not an official wind atlas and must not be
used for siting, investment or engineering decisions.
"""

import unicodedata

VERSAO = "1.0.0"
DATA_REFERENCIA = "2026-12-17"

AVISOS = {
    "en": "Fictional demonstration data — not an official wind atlas.",
    "pt": "Dados fictícios de demonstração — não é um atlas eólico oficial.",
    "es": "Datos ficticios de demostración — no es un atlas eólico oficial.",
}

# Fictional fixed dataset. x/y are normalized map positions (0-100) used
# only to lay out the clickable region grid in the web UI.
REGIOES = [
    {"id": "ponta-do-farol", "nome": "Ponta do Farol", "vento_ms": 10.2,
     "parques": 17, "capacidade_mw": 2310, "turbinas": 505,
     "fator_capacidade": 0.49, "direcao": "NE", "x": 86, "y": 16},
    {"id": "cume-ventoso", "nome": "Cume Ventoso", "vento_ms": 9.8,
     "parques": 12, "capacidade_mw": 1640, "turbinas": 372,
     "fator_capacidade": 0.47, "direcao": "N", "x": 28, "y": 20},
    {"id": "costa-serena", "nome": "Costa Serena", "vento_ms": 9.4,
     "parques": 14, "capacidade_mw": 1820, "turbinas": 410,
     "fator_capacidade": 0.46, "direcao": "NE", "x": 76, "y": 34},
    {"id": "estreito-norte", "nome": "Estreito Norte", "vento_ms": 9.1,
     "parques": 10, "capacidade_mw": 1290, "turbinas": 298,
     "fator_capacidade": 0.44, "direcao": "NE", "x": 56, "y": 10},
    {"id": "ilha-brisa", "nome": "Ilha Brisa", "vento_ms": 8.9,
     "parques": 7, "capacidade_mw": 860, "turbinas": 196,
     "fator_capacidade": 0.42, "direcao": "E", "x": 92, "y": 58},
    {"id": "planalto-dos-ventos", "nome": "Planalto dos Ventos",
     "vento_ms": 8.7, "parques": 11, "capacidade_mw": 1350,
     "turbinas": 320, "fator_capacidade": 0.43, "direcao": "E",
     "x": 52, "y": 46},
    {"id": "chapada-alta", "nome": "Chapada Alta", "vento_ms": 8.2,
     "parques": 9, "capacidade_mw": 1080, "turbinas": 255,
     "fator_capacidade": 0.41, "direcao": "E", "x": 44, "y": 30},
    {"id": "serra-azul", "nome": "Serra Azul", "vento_ms": 7.9,
     "parques": 8, "capacidade_mw": 940, "turbinas": 210,
     "fator_capacidade": 0.40, "direcao": "SE", "x": 62, "y": 64},
    {"id": "deserto-de-sal", "nome": "Deserto de Sal", "vento_ms": 7.4,
     "parques": 6, "capacidade_mw": 720, "turbinas": 168,
     "fator_capacidade": 0.37, "direcao": "W", "x": 16, "y": 50},
    {"id": "vale-do-siroco", "nome": "Vale do Siroco", "vento_ms": 6.8,
     "parques": 5, "capacidade_mw": 520, "turbinas": 130,
     "fator_capacidade": 0.34, "direcao": "S", "x": 38, "y": 72},
    {"id": "colinas-verdes", "nome": "Colinas Verdes", "vento_ms": 6.3,
     "parques": 4, "capacidade_mw": 430, "turbinas": 104,
     "fator_capacidade": 0.32, "direcao": "SW", "x": 30, "y": 88},
    {"id": "baia-tranquila", "nome": "Baía Tranquila", "vento_ms": 5.9,
     "parques": 3, "capacidade_mw": 310, "turbinas": 78,
     "fator_capacidade": 0.29, "direcao": "SE", "x": 70, "y": 84},
]

ORDENACOES = ("vento", "capacidade", "parques", "nome")


class ErroAtlas(ValueError):
    """Invalid query for the atlas."""


def _normalizar(texto):
    decomposto = unicodedata.normalize("NFKD", str(texto).lower())
    return "".join(c for c in decomposto if not unicodedata.combining(c))


def classe_vento(vento_ms):
    """Wind class key: weak / moderate / good / excellent."""
    if vento_ms < 6.0:
        return "weak"
    if vento_ms < 7.5:
        return "moderate"
    if vento_ms < 9.0:
        return "good"
    return "excellent"


def energia_anual_gwh(regiao):
    """Estimated yearly energy: MW x capacity factor x 8760 h."""
    return round(regiao["capacidade_mw"] * regiao["fator_capacidade"]
                 * 8760 / 1000, 1)


def ficha(regiao):
    """Public record for one region, with derived fields."""
    return {
        "id": regiao["id"],
        "nome": regiao["nome"],
        "vento_ms": regiao["vento_ms"],
        "classe": classe_vento(regiao["vento_ms"]),
        "parques": regiao["parques"],
        "capacidade_mw": regiao["capacidade_mw"],
        "turbinas": regiao["turbinas"],
        "fator_capacidade": regiao["fator_capacidade"],
        "energia_anual_gwh": energia_anual_gwh(regiao),
        "direcao": regiao["direcao"],
        "x": regiao["x"],
        "y": regiao["y"],
    }


def buscar(termo, regioes=None):
    """Accent-insensitive substring search over region names."""
    base = REGIOES if regioes is None else regioes
    agulha = _normalizar(termo or "").strip()
    if not agulha:
        return list(base)
    return [r for r in base if agulha in _normalizar(r["nome"])]


def filtrar(vento_min=0.0, regioes=None):
    """Keep regions whose mean wind is at least ``vento_min`` m/s."""
    base = REGIOES if regioes is None else regioes
    return [r for r in base if r["vento_ms"] >= vento_min]


def ranking(criterio="vento", regioes=None):
    """Sort regions by wind, capacity, farm count or name."""
    if criterio not in ORDENACOES:
        raise ErroAtlas(
            f"unknown sort '{criterio}'; use one of {', '.join(ORDENACOES)}")
    base = list(REGIOES if regioes is None else regioes)
    if criterio == "nome":
        return sorted(base, key=lambda r: _normalizar(r["nome"]))
    chave = {"vento": "vento_ms", "capacidade": "capacidade_mw",
             "parques": "parques"}[criterio]
    return sorted(base, key=lambda r: (-r[chave], _normalizar(r["nome"])))


def resumo(regioes):
    """Aggregate totals for a list of regions (raw or ficha records)."""
    if not regioes:
        return {"regioes": 0, "parques": 0, "capacidade_mw": 0,
                "turbinas": 0, "vento_medio_ms": 0.0,
                "energia_anual_gwh": 0.0, "melhor_regiao": None}
    melhor = max(regioes, key=lambda r: r["vento_ms"])
    return {
        "regioes": len(regioes),
        "parques": sum(r["parques"] for r in regioes),
        "capacidade_mw": sum(r["capacidade_mw"] for r in regioes),
        "turbinas": sum(r["turbinas"] for r in regioes),
        "vento_medio_ms": round(
            sum(r["vento_ms"] for r in regioes) / len(regioes), 2),
        "energia_anual_gwh": round(
            sum(energia_anual_gwh(r) for r in regioes), 1),
        "melhor_regiao": melhor["nome"],
    }


def _validar_lang(lang):
    if lang not in AVISOS:
        raise ErroAtlas(f"unknown language '{lang}'; use en, pt or es")
    return lang


def mapear(consulta=None, lang="en"):
    """Main entry point: search + minimum-wind filter + ranking.

    ``consulta`` keys: ``busca`` (str), ``vento_min`` (number 0-20),
    ``ordenar`` (vento|capacidade|parques|nome).
    """
    _validar_lang(lang)
    consulta = {} if consulta is None else consulta
    if not isinstance(consulta, dict):
        raise ErroAtlas("query must be a JSON object")
    busca = consulta.get("busca", "")
    if not isinstance(busca, str):
        raise ErroAtlas("'busca' must be a string")
    vento_min = consulta.get("vento_min", 0)
    if isinstance(vento_min, bool) or not isinstance(vento_min, (int, float)):
        raise ErroAtlas("'vento_min' must be a number")
    if not 0 <= vento_min <= 20:
        raise ErroAtlas("'vento_min' must be between 0 and 20 m/s")
    ordenar = consulta.get("ordenar", "vento")
    selecionadas = ranking(ordenar, filtrar(float(vento_min), buscar(busca)))
    return {
        "agente": "ara1042",
        "data_referencia": DATA_REFERENCIA,
        "aviso": AVISOS[lang],
        "consulta": {"busca": busca, "vento_min": float(vento_min),
                     "ordenar": ordenar},
        "regioes": [ficha(r) for r in selecionadas],
        "resumo": resumo(selecionadas),
    }


def demo(lang="en"):
    """Deterministic offline demonstration (fixed fictional data)."""
    resultado = mapear({"vento_min": 8.0, "ordenar": "vento"}, lang=lang)
    resultado["demo"] = True
    return resultado


def grafico_svg():
    """Deterministic SVG bar chart: mean wind per region, ranked."""
    ordenadas = ranking("vento")
    largura, altura = 920, 480
    margem_esq, margem_dir, topo, base = 190, 90, 64, 430
    util = largura - margem_esq - margem_dir
    maximo = 12.0
    passo = (base - topo) / len(ordenadas)
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        '<rect width="100%" height="100%" fill="#06121f"/>',
        '<text x="32" y="38" font-family="sans-serif" font-size="22" '
        'font-weight="bold" fill="#e8f4ff">ARA 1042 · Wind Energy Atlas</text>',
        '<text x="32" y="58" font-family="sans-serif" font-size="12" '
        'fill="#7fb3d9">Mean wind by region (m/s) — fictional demo data</text>',
    ]
    for i, r in enumerate(ordenadas):
        y = topo + 14 + i * passo
        w = util * r["vento_ms"] / maximo
        cor = "#38bdf8" if r["vento_ms"] >= 9 else (
            "#2563eb" if r["vento_ms"] >= 7.5 else "#1e40af")
        partes.append(
            f'<text x="{margem_esq - 12}" y="{y + 13:.1f}" text-anchor="end" '
            f'font-family="sans-serif" font-size="12" fill="#cfe9ff">'
            f'{r["nome"]}</text>')
        partes.append(
            f'<rect x="{margem_esq}" y="{y:.1f}" width="{w:.1f}" '
            f'height="{passo - 8:.1f}" rx="6" fill="{cor}"/>')
        partes.append(
            f'<text x="{margem_esq + w + 10:.1f}" y="{y + 13:.1f}" '
            f'font-family="sans-serif" font-size="12" fill="#e8f4ff">'
            f'{r["vento_ms"]:.1f} m/s · {r["parques"]} farms</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
