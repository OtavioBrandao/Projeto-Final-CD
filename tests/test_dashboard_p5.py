"""Testes automatizados para os módulos do Dashboard Interativo."""

from __future__ import annotations

import unittest

from src.p5_integracao.dados_dashboard import consolidar_dados_projeto, intervalo_wilson
from src.p5_integracao.gerar_dashboard import SAIDA_HTML_PADRAO, SAIDA_JSON_PADRAO, executar


class TestDashboardP5(unittest.TestCase):
    def test_intervalo_wilson(self) -> None:
        lo, hi = intervalo_wilson(10240, 145342)
        self.assertAlmostEqual(lo, 6.915, places=2)
        self.assertAlmostEqual(hi, 7.178, places=2)
        self.assertEqual(intervalo_wilson(0, 0), (0.0, 0.0))

    def test_consolidar_dados_projeto(self) -> None:
        dados = consolidar_dados_projeto()
        self.assertEqual(dados["meta"]["total_tratado"], 145342)
        self.assertEqual(dados["meta"]["total_fatais"], 10240)
        self.assertAlmostEqual(dados["meta"]["taxa_fatal_pct"], 7.05, places=2)

        for chave in ("p1_engenharia", "p2_eda", "p3_modelagem", "p4_explicabilidade", "explorador"):
            self.assertIn(chave, dados)

        cubo_geral = dados["explorador"]["cubo_geral"]
        soma_n = sum(r[8] for r in cubo_geral["rows"])
        soma_fatais = sum(r[9] for r in cubo_geral["rows"])
        self.assertEqual(soma_n, 145342)
        self.assertEqual(soma_fatais, 10240)

        top10_a = dados["p3_modelagem"]["ganho_2025"]["xgboost_A"][9]
        top10_b = dados["p3_modelagem"]["ganho_2025"]["xgboost_B"][9]
        self.assertEqual(top10_a["pct_acidentes"], 10)
        self.assertAlmostEqual(top10_a["pct_mortes"], 50.74, places=1)
        self.assertAlmostEqual(top10_b["pct_mortes"], 26.31, places=1)

    def test_gerar_dashboard_html(self) -> None:
        caminho = executar(SAIDA_HTML_PADRAO, SAIDA_JSON_PADRAO)
        self.assertTrue(caminho.exists())
        conteudo = caminho.read_text(encoding="utf-8")
        self.assertIn("Letalidade em Acidentes nas Rodovias Federais Brasileiras", conteudo)
        self.assertIn("145.342", conteudo)
        self.assertNotIn("__DADOS_JSON_PLACEHOLDER__", conteudo)
        self.assertNotIn("Pessoa 1", conteudo)
        self.assertNotIn("Pessoa 2", conteudo)
        self.assertNotIn("Pessoa 3", conteudo)
        self.assertNotIn("Pessoa 4", conteudo)


if __name__ == "__main__":
    unittest.main()
