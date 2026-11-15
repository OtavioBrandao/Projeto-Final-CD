"""Aplicação Streamlit para o Painel Analítico de Segurança Viária (PRF 2024–2025).

Pode ser executada com:
    streamlit run src/p5_integracao/app_streamlit.py
"""

from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.p5_integracao.dados_dashboard import SAIDA_PADRAO, consolidar_dados_projeto
from src.p5_integracao.gerar_dashboard import SAIDA_HTML_PADRAO, executar as gerar_tudo


def main() -> None:
    import pandas as pd
    import streamlit as st
    import streamlit.components.v1 as components

    st.set_page_config(
        page_title="PRF 2024–2025 · Painel Analítico de Segurança Viária",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    if not SAIDA_HTML_PADRAO.exists() or not SAIDA_PADRAO.exists():
        gerar_tudo(SAIDA_HTML_PADRAO, SAIDA_PADRAO)

    modo = st.sidebar.radio(
        "Modo de Visualização",
        ["Painel Interativo Completo", "Visão Tabular e Figuras Estáticas"],
        index=0,
    )

    if modo == "Painel Interativo Completo":
        html_content = SAIDA_HTML_PADRAO.read_text(encoding="utf-8")
        components.html(html_content, height=1080, scrolling=True)
        return

    dados = consolidar_dados_projeto()
    st.title("Letalidade em Acidentes nas Rodovias Federais Brasileiras (2024–2025)")
    st.caption(dados["meta"]["instituicao"])

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Acidentes Tratados", f"{dados['meta']['total_tratado']:,}".replace(",", "."), "99,73% retidos")
    c2.metric("Acidentes Fatais", f"{dados['meta']['total_fatais']:,}".replace(",", "."), "2024 + 2025")
    c3.metric("Taxa de Letalidade", f"{dados['meta']['taxa_fatal_pct']:.2f}%", "IC 95%: 6,92%–7,18%")
    c4.metric("Top 10% Risco (Modelo A)", "50,7% das mortes", "Lift 5,07×")

    aba1, aba2, aba3, aba4 = st.tabs([
        "Engenharia de Dados",
        "Análise Estatística",
        "Modelagem Preditiva",
        "Explicabilidade e Negócios",
    ])

    with aba1:
        st.subheader("Etapas do Pipeline e Tratamento de Outliers")
        st.dataframe(pd.DataFrame(dados["p1_engenharia"]["outliers"]), use_container_width=True)
        fig_funil = RAIZ / "docs" / "figuras" / "funil_linhas.png"
        if fig_funil.exists():
            st.image(str(fig_funil), caption="Funil de retenção de registros")

    with aba2:
        st.subheader("Fatores de Risco (Comparações 2×2)")
        st.dataframe(pd.DataFrame(dados["p2_eda"]["fatores_risco"]), use_container_width=True)
        col_a, col_b = st.columns(2)
        f1 = RAIZ / "reports" / "figuras" / "p2_fig1_risco_relativo.png"
        f2 = RAIZ / "reports" / "figuras" / "p2_fig2_hora_do_dia.png"
        if f1.exists():
            col_a.image(str(f1), caption="Forest plot de Risco Relativo")
        if f2.exists():
            col_b.image(str(f2), caption="Volume vs. Letalidade por Hora")

    with aba3:
        st.subheader("Desempenho no Teste Temporal de 2025")
        st.dataframe(pd.DataFrame(dados["p3_modelagem"]["metricas_2025"]), use_container_width=True)
        col_a, col_b = st.columns(2)
        f_pr = RAIZ / "reports" / "p3_final" / "figuras" / "precision_recall_2025.png"
        f_cal = RAIZ / "reports" / "p3_final" / "figuras" / "calibracao_2025.png"
        if f_pr.exists():
            col_a.image(str(f_pr), caption="Curva Precision-Recall (2025)")
        if f_cal.exists():
            col_b.image(str(f_cal), caption="Calibração Probabilística (2025)")

    with aba4:
        st.subheader("Concentração de Risco e Segmentos Prioritários")
        st.dataframe(pd.DataFrame(dados["p4_explicabilidade"]["segmentos_insights"]), use_container_width=True)
        col_a, col_b = st.columns(2)
        f_ganho = RAIZ / "reports" / "p4" / "figuras" / "p4_curva_ganho_2025.png"
        f_shap = RAIZ / "reports" / "p4" / "figuras" / "p4_shap_importancia_A.png"
        if f_ganho.exists():
            col_a.image(str(f_ganho), caption="Curva de Ganho em 2025")
        if f_shap.exists():
            col_b.image(str(f_shap), caption="Importância Global TreeSHAP (Cenário A)")


if __name__ == "__main__":
    main()
