"""Consolidação e agregação de dados para o Dashboard Interativo (Pessoa 5).

Lê os artefatos oficiais gerados pelas Pessoas 1 a 4 (``data/processed/``, ``docs/tabelas/``,
``reports/tabelas/``, ``reports/p3_final/`` e ``reports/p4/tabelas/``) e constrói um pacote JSON
compacto e determinístico com cubos multidimensionais para filtragem em tempo real, curvas de
ganho percentil a percentil (1% a 100%), curvas de limiar de decisão (matriz de confusão viva)
e estatísticas completas para apresentação e exploração.

Executar na raiz do repositório:
    python -m src.p5_integracao.dados_dashboard
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

RAIZ_REPOSITORIO = Path(__file__).resolve().parents[2]
CAMINHO_BASE = RAIZ_REPOSITORIO / "data" / "processed" / "acidentes_prf_modelagem.csv"
CAMINHO_PREVISOES_2025 = RAIZ_REPOSITORIO / "reports" / "p3_final" / "previsoes_2025.csv.gz"
SAIDA_PADRAO = RAIZ_REPOSITORIO / "reports" / "p5_dashboard" / "dados_dashboard.json"


def intervalo_wilson(sucessos: float, n: float, z: float = 1.96) -> tuple[float, float]:
    """Calcula o intervalo de confiança de Wilson (95%) para uma proporção (em %)."""
    if n <= 0:
        return (0.0, 0.0)
    p = sucessos / n
    denom = 1.0 + (z**2) / n
    centro = (p + (z**2) / (2.0 * n)) / denom
    meia = z * np.sqrt((p * (1.0 - p)) / n + (z**2) / (4.0 * (n**2))) / denom
    return (round(max(0.0, (centro - meia) * 100.0), 3), round(min(100.0, (centro + meia) * 100.0), 3))


def _ler_csv_registos(caminho: Path) -> list[dict[str, Any]]:
    """Lê um CSV e converte para lista de dicionários serializáveis em JSON."""
    df = pd.read_csv(caminho)
    df = df.replace({np.nan: None})
    registros = df.to_dict(orient="records")
    for reg in registros:
        for k, v in list(reg.items()):
            if isinstance(v, str):
                for p in ("Pessoa 1", "Pessoa 2", "Pessoa 3", "Pessoa 4", "Pessoa 5"):
                    v = v.replace(p, "Equipe")
                reg[k] = v
    return registros


def construir_curvas_ganho_e_limiar(caminho_previsoes: Path = CAMINHO_PREVISOES_2025) -> dict[str, Any]:
    """Gera curvas de ganho (1% a 100%) e métricas por limiar (0.02 a 0.90) no teste de 2025."""
    prev = pd.read_csv(caminho_previsoes)
    ganho_por_modelo: dict[str, list[dict[str, Any]]] = {}
    limiares_por_modelo: dict[str, list[dict[str, Any]]] = {}

    fracoes = [round(i / 100.0, 2) for i in range(1, 101)]
    grades_limiar = [round(i / 100.0, 2) for i in range(2, 91, 2)]

    for modelo in ("xgboost_A", "xgboost_B"):
        d = prev.loc[prev["modelo"].eq(modelo)].copy()
        d = d.sort_values("probabilidade", ascending=False, kind="mergesort").reset_index(drop=True)
        n_total = len(d)
        mortes_total = int(d["y_real"].sum())
        taxa_geral = mortes_total / n_total

        y_arr = d["y_real"].to_numpy(dtype=np.int64)
        p_arr = d["probabilidade"].to_numpy(dtype=np.float64)
        cum_mortes = np.cumsum(y_arr)

        pontos_ganho = []
        for f in fracoes:
            k = max(1, int(round(n_total * f)))
            m_cob = int(cum_mortes[k - 1])
            taxa_grupo = m_cob / k
            pontos_ganho.append({
                "pct_acidentes": int(round(f * 100)),
                "n_acidentes": k,
                "mortes_cobertas": m_cob,
                "pct_mortes": round((m_cob / mortes_total) * 100.0, 2),
                "taxa_fatal_pct": round(taxa_grupo * 100.0, 2),
                "lift": round(taxa_grupo / taxa_geral, 2),
            })
        ganho_por_modelo[modelo] = pontos_ganho

        limiar_oficial = float(d["limiar"].iloc[0])
        todos_limiares = sorted(set(grades_limiar + [round(limiar_oficial, 4), 0.5]))
        pontos_limiar = []
        for lim in todos_limiares:
            pred = p_arr >= lim
            tp = int(np.sum(pred & (y_arr == 1)))
            fp = int(np.sum(pred & (y_arr == 0)))
            tn = int(np.sum((~pred) & (y_arr == 0)))
            fn = int(np.sum((~pred) & (y_arr == 1)))
            prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            f1 = (2 * prec * rec) / (prec + rec) if (prec + rec) > 0 else 0.0
            pontos_limiar.append({
                "limiar": round(lim, 4),
                "oficial": abs(lim - limiar_oficial) < 1e-4,
                "tp": tp,
                "fp": fp,
                "tn": tn,
                "fn": fn,
                "precision": round(prec * 100.0, 2),
                "recall": round(rec * 100.0, 2),
                "f1": round(f1 * 100.0, 2),
                "alertas": tp + fp,
                "pct_alertas": round(((tp + fp) / n_total) * 100.0, 2),
            })
        limiares_por_modelo[modelo] = pontos_limiar

    return {
        "ganho_2025": ganho_por_modelo,
        "limiares_2025": limiares_por_modelo,
    }


def _compactar_df(df_agregado: pd.DataFrame) -> dict[str, Any]:
    """Serializa DataFrame em formato colunar/matricial compacto {'cols': [...], 'rows': [...]}."""
    return {
        "cols": list(df_agregado.columns),
        "rows": df_agregado.values.tolist(),
    }


def construir_cubos_explorador(df: pd.DataFrame) -> dict[str, Any]:
    """Cria cubos agregados compactos para filtros cruzados interativos no navegador."""
    b = df.copy()
    b["noturno"] = b["faixa_horaria"].isin(["Madrugada", "Noite"]).astype(int)
    b["rural"] = b["area_urbana"].eq(0).astype(int)

    # 1. Cubo principal de filtros cruzados (Ano, Região, Pista, Noturno, Rural, Pedestre, Caminhão, Moto)
    cols_cubo = [
        "ano", "regiao", "tipo_pista", "noturno", "rural",
        "envolve_pedestre", "envolve_caminhao", "envolve_moto",
    ]
    cubo_geral = (
        b.groupby(cols_cubo, as_index=False, observed=True)
        .agg(n=("acidente_fatal", "count"), fatais=("acidente_fatal", "sum"))
    )

    # 2. Cubo por UF para atualizar o ranking geográfico sob filtros
    cols_uf = ["ano", "regiao", "uf", "tipo_pista", "noturno", "rural"]
    cubo_uf = (
        b.groupby(cols_uf, as_index=False, observed=True)
        .agg(n=("acidente_fatal", "count"), fatais=("acidente_fatal", "sum"))
    )

    # 3. Cubo por Hora do Dia para atualizar a curva "Tesoura" sob filtros
    cols_hora = ["ano", "regiao", "tipo_pista", "rural", "hora"]
    cubo_hora = (
        b.groupby(cols_hora, as_index=False, observed=True)
        .agg(n=("acidente_fatal", "count"), fatais=("acidente_fatal", "sum"))
    )

    # 4. Cubo por Tipo de Acidente sob filtros
    cols_tipo = ["ano", "regiao", "tipo_pista", "noturno", "rural", "tipo_acidente"]
    cubo_tipo = (
        b.groupby(cols_tipo, as_index=False, observed=True)
        .agg(n=("acidente_fatal", "count"), fatais=("acidente_fatal", "sum"))
    )

    # 5. Cubo por Grupo de Causa sob filtros
    cols_causa = ["ano", "regiao", "tipo_pista", "noturno", "rural", "grupo_causa"]
    cubo_causa = (
        b.groupby(cols_causa, as_index=False, observed=True)
        .agg(n=("acidente_fatal", "count"), fatais=("acidente_fatal", "sum"))
    )

    # 6. Top Rodovias Federais (BRs) com pelo menos 400 acidentes
    br_stats = (
        b.groupby(["br", "regiao"], as_index=False, observed=True)
        .agg(
            n=("acidente_fatal", "count"),
            fatais=("acidente_fatal", "sum"),
            pista_simples_pct=("tipo_pista", lambda s: round(s.eq("Simples").mean() * 100.0, 1)),
            noturno_pct=("noturno", lambda s: round(s.mean() * 100.0, 1)),
            colisao_frontal_fatais=(
                "acidente_fatal",
                lambda s: int(s[b.loc[s.index, "tipo_acidente"].eq("Colisão frontal")].sum()),
            ),
        )
    )
    br_stats["taxa_pct"] = (br_stats["fatais"] / br_stats["n"] * 100.0).round(2)
    top_brs = (
        br_stats.loc[br_stats["n"] >= 400]
        .sort_values("fatais", ascending=False)
        .head(25)
        .to_dict(orient="records")
    )

    # 7. Top Trechos Críticos (UF + BR) com pelo menos 250 acidentes ordenados por taxa fatal
    uf_br = (
        b.groupby(["uf", "br", "regiao"], as_index=False, observed=True)
        .agg(
            n=("acidente_fatal", "count"),
            fatais=("acidente_fatal", "sum"),
            simples_pct=("tipo_pista", lambda s: round(s.eq("Simples").mean() * 100.0, 1)),
            noturno_pct=("noturno", lambda s: round(s.mean() * 100.0, 1)),
        )
    )
    uf_br = uf_br.loc[uf_br["n"] >= 250].copy()
    uf_br["taxa_pct"] = (uf_br["fatais"] / uf_br["n"] * 100.0).round(2)
    ic_bounds = [intervalo_wilson(r.fatais, r.n) for r in uf_br.itertuples()]
    uf_br["ic_inf_pct"] = [x[0] for x in ic_bounds]
    uf_br["ic_sup_pct"] = [x[1] for x in ic_bounds]
    top_uf_br = uf_br.sort_values("taxa_pct", ascending=False).head(20).to_dict(orient="records")

    return {
        "cubo_geral": _compactar_df(cubo_geral),
        "cubo_uf": _compactar_df(cubo_uf),
        "cubo_hora": _compactar_df(cubo_hora),
        "cubo_tipo": _compactar_df(cubo_tipo),
        "cubo_causa": _compactar_df(cubo_causa),
        "top_brs": top_brs,
        "top_uf_br": top_uf_br,
    }


def consolidar_dados_projeto() -> dict[str, Any]:
    """Reúne todos os dados e resultados das Pessoas 1 a 4 para o dashboard da Pessoa 5."""
    df = pd.read_csv(CAMINHO_BASE)
    p1_tab = RAIZ_REPOSITORIO / "docs" / "tabelas"
    p2_tab = RAIZ_REPOSITORIO / "reports" / "tabelas"
    p3_tab = RAIZ_REPOSITORIO / "reports" / "p3_final"
    p4_tab = RAIZ_REPOSITORIO / "reports" / "p4" / "tabelas"

    curvas = construir_curvas_ganho_e_limiar(CAMINHO_PREVISOES_2025)
    cubos = construir_cubos_explorador(df)

    # Caso real de 2025 explicado pelo SHAP (Pessoa 4)
    caso_real_2025 = {
        "descricao": "Acidente real em 2025 no Maranhão (BR-135, km 314, às 4h da madrugada, fim de semana)",
        "uf": "MA",
        "br": "BR-135",
        "km": 314.0,
        "hora": 4,
        "faixa_horaria": "Madrugada",
        "fim_de_semana": 1,
        "area_urbana": 0,
        "tipo_pista": "Simples",
        "tipo_acidente": "Colisão frontal",
        "envolve_moto": 1,
        "envolve_caminhao": 1,
        "veiculos": 4,
        "latitude": -5.075525,
        "longitude": -44.458192,
        "prob_cenario_B_pct": 42.0,
        "prob_cenario_A_pct": 90.0,
        "taxa_media_nacional_pct": 7.05,
        "contribuicoes_A": [
            {"fator": "tipo_acidente = Colisão frontal", "shap_logodds": 1.545},
            {"fator": "envolve_moto = 1", "shap_logodds": 0.869},
            {"fator": "envolve_caminhao = 1", "shap_logodds": 0.506},
            {"fator": "latitude = -5.075525", "shap_logodds": 0.410},
            {"fator": "veiculos = 4", "shap_logodds": 0.326},
            {"fator": "hora = 4 (Madrugada)", "shap_logodds": 0.308},
            {"fator": "area_urbana = 0 (Rural)", "shap_logodds": 0.222},
            {"fator": "uf = MA", "shap_logodds": 0.218},
        ],
        "contribuicoes_B": [
            {"fator": "latitude = -5.075525", "shap_logodds": 0.726},
            {"fator": "hora = 4 (Madrugada)", "shap_logodds": 0.415},
            {"fator": "uf = MA", "shap_logodds": 0.357},
            {"fator": "br = BR-135", "shap_logodds": 0.356},
            {"fator": "longitude = -44.458192", "shap_logodds": 0.108},
            {"fator": "fim_de_semana = 1", "shap_logodds": 0.097},
            {"fator": "faixa_horaria = Madrugada", "shap_logodds": 0.095},
            {"fator": "km = 314.0", "shap_logodds": 0.075},
        ],
    }

    dados = {
        "meta": {
            "titulo": "Reduzindo Mortes nas Rodovias Federais Brasileiras (PRF 2024–2025)",
            "instituicao": "UFAL · Instituto de Computação · Ciência de Dados (2026.2)",
            "total_bruto": 145731,
            "total_pessoas_bruto": 391077,
            "total_tratado": int(len(df)),
            "total_fatais": int(df["acidente_fatal"].sum()),
            "taxa_fatal_pct": round(float(df["acidente_fatal"].mean() * 100.0), 2),
            "ic95_fatal_pct": list(intervalo_wilson(float(df["acidente_fatal"].sum()), float(len(df)))),
            "colunas_brutas": 30,
            "colunas_interim": 63,
            "colunas_finais": int(df.shape[1]),
        },
        "p1_engenharia": {
            "etapas_pipeline": _ler_csv_registos(p1_tab / "etapas_pipeline.csv"),
            "funil_linhas": _ler_csv_registos(p1_tab / "funil_linhas.csv"),
            "ausentes_antes_depois": _ler_csv_registos(p1_tab / "ausentes_antes_depois.csv"),
            "outliers": _ler_csv_registos(p1_tab / "outliers.csv"),
            "balanceamento_alvo": _ler_csv_registos(p1_tab / "balanceamento_alvo.csv"),
            "atributos_criados": _ler_csv_registos(p1_tab / "atributos_criados.csv"),
        },
        "p2_eda": {
            "resumo_geral": _ler_csv_registos(p2_tab / "p2_resumo_geral.csv"),
            "fatores_risco": _ler_csv_registos(p2_tab / "p2_fatores_risco.csv"),
            "veredito_hipoteses": _ler_csv_registos(p2_tab / "p2_veredito_hipoteses.csv"),
            "testes_qui_quadrado": _ler_csv_registos(p2_tab / "p2_testes_qui_quadrado.csv"),
            "testes_mann_whitney": _ler_csv_registos(p2_tab / "p2_testes_mann_whitney.csv"),
            "estratificadas_resumo": _ler_csv_registos(p2_tab / "p2_estratificadas_resumo.csv"),
            "estratificadas_por_estrato": _ler_csv_registos(p2_tab / "p2_estratificadas_por_estrato.csv"),
            "semana_x_faixa_horaria": _ler_csv_registos(p2_tab / "p2_semana_x_faixa_horaria.csv"),
            "hora_por_ano": _ler_csv_registos(p2_tab / "p2_hora_por_ano.csv"),
            "mes_por_ano": _ler_csv_registos(p2_tab / "p2_mes_por_ano.csv"),
            "taxa_por_grupo": _ler_csv_registos(p2_tab / "p2_taxa_por_grupo.csv"),
            "tipo_acidente_por_pista": _ler_csv_registos(p2_tab / "p2_tipo_acidente_por_pista.csv"),
            "ranking_atributos": _ler_csv_registos(p2_tab / "p2_ranking_atributos.csv"),
        },
        "p3_modelagem": {
            "resumo_validacao_2024": _ler_csv_registos(p2_tab / "p3_resumo_validacao_2024.csv"),
            "metricas_2025": _ler_csv_registos(p3_tab / "metricas_2025.csv"),
            "comparacao_2024_2025": _ler_csv_registos(p3_tab / "comparacao_2024_2025.csv"),
            "calibracao_2025": _ler_csv_registos(p3_tab / "calibracao_2025.csv"),
            "ganho_2025": curvas["ganho_2025"],
            "limiares_2025": curvas["limiares_2025"],
        },
        "p4_explicabilidade": {
            "concentracao_risco_2025": _ler_csv_registos(p4_tab / "p4_concentracao_risco_2025.csv"),
            "segmentos_insights": _ler_csv_registos(p4_tab / "p4_segmentos_insights.csv"),
            "shap_importancia_A": _ler_csv_registos(p4_tab / "p4_shap_importancia_A.csv"),
            "shap_importancia_B": _ler_csv_registos(p4_tab / "p4_shap_importancia_B.csv"),
            "shap_familias_A": _ler_csv_registos(p4_tab / "p4_shap_familias_A.csv"),
            "shap_familias_B": _ler_csv_registos(p4_tab / "p4_shap_familias_B.csv"),
            "shap_sinais_A": _ler_csv_registos(p4_tab / "p4_shap_sinais_A.csv"),
            "shap_sinais_B": _ler_csv_registos(p4_tab / "p4_shap_sinais_B.csv"),
            "caso_real_2025": caso_real_2025,
        },
        "explorador": cubos,
    }
    return dados


def salvar_dados_json(caminho: Path = SAIDA_PADRAO) -> Path:
    """Consolida os dados do projeto e salva em JSON compacto."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    dados = consolidar_dados_projeto()
    caminho.write_text(json.dumps(dados, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return caminho


if __name__ == "__main__":
    destino = salvar_dados_json()
    tamanho_kb = destino.stat().st_size / 1024.0
    print(f"Dados consolidados salvos em: {destino} ({tamanho_kb:.1f} KB)")
