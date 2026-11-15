# Painel Analítico Interativo — PRF 2024–2025 (`src/p5_integracao`)

Esta pasta consolida todos os artefatos do projeto em um **Painel Analítico Interativo** de apresentação e exploração executiva.

## Estrutura dos Módulos (`src/p5_integracao/`)

| Arquivo | Papel |
|---|---|
| `dados_dashboard.py` | Lê as tabelas oficiais (`docs/tabelas/`, `reports/tabelas/`, `reports/p3_final/`, `reports/p4/tabelas/`) e a base tratada (`data/processed/acidentes_prf_modelagem.csv`), construindo cubos multidimensionais para filtros cruzados em tempo real, curvas de ganho percentil a percentil (`1%` a `100%`) e curvas de limiar (`reports/p5_dashboard/dados_dashboard.json`). |
| `gerar_dashboard.py` | Gera o painel interativo autossuficiente em arquivo único (`reports/p5_dashboard/dashboard_prf.html`), que funciona diretamente em qualquer navegador sem precisar de servidor externo. |
| `servidor.py` | Servidor web local (`FastAPI` + `Uvicorn`) para abrir e apresentar o dashboard em `http://127.0.0.1:8501`. |
| `app_streamlit.py` | Aplicação compatível com `Streamlit` (`streamlit run src/p5_integracao/app_streamlit.py`). |

## Abas do Painel Interativo

1. **Visão Executiva:** síntese das 3 recomendações acionáveis, sustentação estatística/SHAP, métrica de acompanhamento, estabilidade temporal (2024 vs. 2025) e contrapontos empíricos (chuva, feriados e controle de confusão para motocicletas).
2. **Explorador Multidimensional (145.342 ocorrências):** recortes rápidos com realce visual ativo e filtros cruzados por *Ano*, *Região*, *Tipo de Pista*, *Turno*, *Zona* e *Envolvido*, recalculando instantaneamente o **IC 95% de Wilson**, o **Risco Relativo (RR)**, o ranking por **UF**, a curva horária (**Efeito Tesoura**), os **Tipos de Acidente** e as **Causas / Top BRs**.
3. **Engenharia de Dados:** fluxo interativo das 8 etapas do pipeline (`145.731 × 30` → integração com `391.077` envolvidos → remoção de 389 registros fora de escopo → `145.342 × 42`), tratamento de valores inválidos, outliers por IQR e prevenção de vazamento de alvo.
4. **Análise Estatística:** Forest Plot interativo dos 13 fatores de risco (com alternância entre IC 95% geral e réplica 2024 vs. 2025), estratificação de **Cochran-Mantel-Haenszel (CMH)**, matriz Dia × Turno e veredito das 9 hipóteses (`H1`–`H9`).
5. **Modelagem Preditiva:** comparação dos 42 ajustes na validação cruzada em 2024, calibração probabilística e **Simulador Interativo de Limiar de Decisão (`0,02` a `0,90`)** atualizando em tempo real a Matriz de Confusão (`TP`, `FP`, `FN`, `TN`), *Precision*, *Recall* e *F1-Score* nos 72.336 acidentes de 2025.
6. **Explicabilidade & Risco (TreeSHAP):** simulador operacional de priorização de recursos (`Top 1%` a `Top 50%` para os Cenários A e B), importância global TreeSHAP, estudo de caso real de 2025 no Maranhão (`42%` no Cenário B → `90%` no Cenário A) e **Calculadora Interativa de Risco**.

## Como executar

```bash
# 1. Gerar/atualizar o JSON consolidado e o HTML interativo autônomo:
python -m src.p5_integracao.gerar_dashboard

# 2. Iniciar o servidor local na porta 8501 (abre no navegador):
python -m src.p5_integracao.servidor

# 3. Ou rodar via Streamlit (se instalado no ambiente):
streamlit run src/p5_integracao/app_streamlit.py

# 4. Rodar os testes automatizados:
python -m unittest tests/test_dashboard_p5.py -v
```
