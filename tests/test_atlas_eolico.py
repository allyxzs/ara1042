"""Tests for ARA 1042 — core, API/page and the three languages."""

import json
import os
import re
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from atlas_eolico import core  # noqa: E402
from atlas_eolico.server import fazer_handler  # noqa: E402
from atlas_eolico.web import PAGINA  # noqa: E402


def _dicionarios_i18n():
    """Extract the I18N object from the page and parse it as JSON."""
    inicio = PAGINA.index("const I18N = ") + len("const I18N = ")
    profundidade = 0
    for i in range(inicio, len(PAGINA)):
        if PAGINA[i] == "{":
            profundidade += 1
        elif PAGINA[i] == "}":
            profundidade -= 1
            if profundidade == 0:
                return json.loads(PAGINA[inicio:i + 1])
    raise AssertionError("I18N object not closed")


class TestNucleo(unittest.TestCase):
    def test_base_ficticia_fixa(self):
        self.assertEqual(len(core.REGIOES), 12)
        ids = [r["id"] for r in core.REGIOES]
        self.assertEqual(len(ids), len(set(ids)))

    def test_busca_sem_acento(self):
        achadas = core.buscar("baia")
        self.assertEqual([r["nome"] for r in achadas], ["Baía Tranquila"])
        self.assertEqual(len(core.buscar("")), 12)
        self.assertEqual(core.buscar("inexistente"), [])

    def test_filtro_vento_minimo(self):
        fortes = core.filtrar(9.0)
        self.assertEqual(len(fortes), 4)
        self.assertTrue(all(r["vento_ms"] >= 9.0 for r in fortes))

    def test_ranking_por_criterio(self):
        por_vento = core.ranking("vento")
        self.assertEqual(por_vento[0]["nome"], "Ponta do Farol")
        self.assertEqual(por_vento[-1]["nome"], "Baía Tranquila")
        por_capacidade = core.ranking("capacidade")
        self.assertEqual(por_capacidade[0]["capacidade_mw"], 2310)
        por_nome = core.ranking("nome")
        self.assertEqual(por_nome[0]["nome"], "Baía Tranquila")
        with self.assertRaises(core.ErroAtlas):
            core.ranking("altitude")

    def test_classe_e_energia(self):
        self.assertEqual(core.classe_vento(5.9), "weak")
        self.assertEqual(core.classe_vento(6.8), "moderate")
        self.assertEqual(core.classe_vento(8.7), "good")
        self.assertEqual(core.classe_vento(10.2), "excellent")
        ponta = core.REGIOES[0]
        self.assertEqual(core.energia_anual_gwh(ponta), 9915.4)

    def test_resumo(self):
        r = core.resumo(core.REGIOES)
        self.assertEqual(r["regioes"], 12)
        self.assertEqual(r["parques"], 106)
        self.assertEqual(r["capacidade_mw"], 13270)
        self.assertEqual(r["turbinas"], 3046)
        self.assertEqual(r["vento_medio_ms"], 8.22)
        self.assertEqual(r["melhor_regiao"], "Ponta do Farol")
        vazio = core.resumo([])
        self.assertEqual(vazio["regioes"], 0)
        self.assertIsNone(vazio["melhor_regiao"])

    def test_mapear_consulta(self):
        resultado = core.mapear({"vento_min": 8.0, "ordenar": "vento"})
        self.assertEqual(resultado["resumo"]["regioes"], 7)
        self.assertEqual(resultado["regioes"][0]["nome"], "Ponta do Farol")
        self.assertIn("Fictional", resultado["aviso"])
        pt = core.mapear({}, lang="pt")
        self.assertIn("fictícios", pt["aviso"])
        es = core.mapear({}, lang="es")
        self.assertIn("ficticios", es["aviso"])

    def test_mapear_erros(self):
        for consulta in ({"vento_min": 99}, {"vento_min": "forte"},
                         {"busca": 3}, {"ordenar": "cor"}, "não-objeto"):
            with self.assertRaises(core.ErroAtlas):
                core.mapear(consulta)
        with self.assertRaises(core.ErroAtlas):
            core.mapear({}, lang="fr")

    def test_demo_deterministica(self):
        self.assertEqual(core.demo(), core.demo())
        self.assertTrue(core.demo()["demo"])
        self.assertEqual(core.demo()["data_referencia"], "2026-12-17")

    def test_grafico_deterministico(self):
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        self.assertIn("Ponta do Farol", svg)
        self.assertTrue(svg.startswith("<svg"))


class TestApiEPagina(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever,
                                   daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{caminho}", timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def _post(self, caminho, corpo):
        pedido = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}{caminho}",
            data=json.dumps(corpo).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(pedido, timeout=5) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode("utf-8"))

    def test_health_exato(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara1042", "porta": 10420})

    def test_demo_api(self):
        status, corpo = self._get("/api/demo")
        self.assertEqual(status, 200)
        dados = json.loads(corpo)
        self.assertEqual(dados["resumo"]["regioes"], 7)

    def test_post_mapear(self):
        status, dados = self._post(
            "/api/mapear", {"busca": "serra", "vento_min": 0,
                            "ordenar": "vento"})
        self.assertEqual(status, 200)
        self.assertEqual([r["nome"] for r in dados["regioes"]],
                         ["Serra Azul"])

    def test_post_invalido_e_404(self):
        status, dados = self._post("/api/mapear", {"vento_min": 50})
        self.assertEqual(status, 400)
        self.assertIn("erro", dados)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/api/nada")
        self.assertEqual(ctx.exception.code, 404)

    def test_pagina_servida(self):
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("ARA 1042", corpo)
        self.assertIn('id="mapa"', corpo)


class TestTrilingue(unittest.TestCase):
    def test_dicionarios_mesmas_chaves(self):
        i18n = _dicionarios_i18n()
        self.assertEqual(set(i18n), {"en", "pt", "es"})
        chaves = {lang: set(d) for lang, d in i18n.items()}
        self.assertEqual(chaves["en"], chaves["pt"])
        self.assertEqual(chaves["en"], chaves["es"])
        self.assertGreaterEqual(len(chaves["en"]), 25)
        for d in i18n.values():
            self.assertTrue(all(v.strip() for v in d.values()))

    def test_seletor_localstorage_e_padrao_en(self):
        for rotulo in ('data-lang="en"', 'data-lang="pt"', 'data-lang="es"'):
            self.assertIn(rotulo, PAGINA)
        self.assertIn('localStorage.getItem("ara1042-lang") || "en"', PAGINA)
        self.assertIn('localStorage.setItem("ara1042-lang"', PAGINA)
        self.assertIn("document.documentElement.lang", PAGINA)
        self.assertIn('<html lang="en">', PAGINA)

    def test_readmes_existem_e_se_linkam(self):
        nomes = ["README.md", "README.pt-BR.md", "README.es.md"]
        textos = {}
        for nome in nomes:
            caminho = RAIZ / nome
            self.assertTrue(caminho.exists(), nome)
            textos[nome] = caminho.read_text(encoding="utf-8")
        for nome, texto in textos.items():
            for outro in nomes:
                if outro != nome:
                    self.assertIn(f"({outro})", texto,
                                  f"{nome} não linka {outro}")
            self.assertIn("assets/demo.gif", texto)
            self.assertIn("assets/print.png", texto)
            self.assertIn("assets/grafico.svg", texto)
            self.assertIn("127.0.0.1:10420", texto)


if __name__ == "__main__":
    unittest.main()
