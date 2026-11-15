# Guia Técnico e Visual do Painel Analítico Interativo (PRF 2024–2025)

Este documento descreve a arquitetura dos módulos em `src/p5_integracao/` e apresenta o funcionamento detalhado de cada uma das **6 abas interativas** do painel `reports/p5_dashboard/dashboard_prf.html`, acompanhado das capturas de tela de cada seção.

## 1. Arquitetura e Papel de Cada Módulo (`src/p5_integracao/`)

O pacote `src/p5_integracao/` consolida a base processada (`145.342` ocorrências e `42` variáveis), as tabelas estatísticas, as previsões da validação temporal (`2024 -> 2025`) e as decomposições TreeSHAP em uma aplicação interativa autossuficiente.

| Módulo | Responsabilidade Técnica | Principais Funções / Rotas | Saída Gerada |
|---|---|---|---|
| `dados_dashboard.py` | Motor de agregação e cubos multidimensionais: lê a base tratada (`145.342 x 42`), as previsões de teste cego em 2025 (`72.336` ocorrências) e os CSVs analíticos. Pré-computa cubos OLAP compactos (`cubo_geral`, `cubo_uf`, `cubo_hora`, `cubo_tipo`, `cubo_causa`), intervalos de confiança de Wilson a 95%, curvas de ganho percentil a percentil (`1%` a `100%`) e curvas de limiar (`0,02` a `0,90`). | `intervalo_wilson()`, `construir_curvas_ganho_e_limiar()`, `construir_cubos_explorador()`, `consolidar_dados_projeto()`, `salvar_dados_json()` | `reports/p5_dashboard/dados_dashboard.json` (`454,2 KB`) |
| `gerar_dashboard.py` | Compilador do painel interativo single-file: injeta o pacote JSON consolidado diretamente em uma aplicação HTML5/Canvas responsiva com suporte a temas claro/escuro, deep-linking por URL (`?tab=explorador`) e zero dependência de servidor externo. | `gerar_html_dashboard()`, `executar()` | `reports/p5_dashboard/dashboard_prf.html` (`559 KB`) |
| `gerar_guia_prints.py` | Renderizador determinístico de capturas (prints): gera em `1600x980 px` as 6 telas do painel a partir do JSON oficial para documentação, slides e relatórios. | `render_01_visao_executiva()` a `render_06_explicabilidade_risco()`, `gerar_todos_os_prints()` | `reports/p5_dashboard/prints/01_*.png` a `06_*.png` |
| `servidor.py` | Servidor web local (FastAPI + Uvicorn): serve o painel HTML na porta `8501`, expõe endpoint JSON e abre automaticamente o navegador padrão. | `GET /`, `GET /api/dados`, `GET /health` | `http://127.0.0.1:8501` |
| `app_streamlit.py` | Wrapper e painel nativo Streamlit: incorpora o painel interativo HTML/Canvas ou renderiza abas nativas do Streamlit com seletores na barra lateral e download de artefatos. | `carregar_dados()`, `garantir_html()`, interface `st.tabs` | Execução via `streamlit run` |

## 2. Guia Detalhado por Aba do Painel

### 2.1. Aba 1 — Visão Executiva

![Aba 1 — Visão Executiva](prints/01_visao_executiva.png)

- **Objetivo:** fornecer uma síntese executiva imediata do problema e das recomendações práticas sustentadas pelos dados e pelos modelos.
- **Componentes Interativos:**
  1. **Faixa de KPIs Globais:** volume analisado (`145.342` ocorrências e `391.077` envolvidos), taxa nacional de letalidade (`7,05%`, `10.240` acidentes fatais, IC 95% de Wilson `6,92%–7,18%`), UF mais letal (**Alagoas com `12,79%`**, `1,81x` a média nacional) e ganho de concentração no Top 10% do teste de 2025 (`50,7%` das mortes na triagem pós-sinistro vs. `26,3%` na prevenção viária).
  2. **Cartões das 3 Recomendações Prioritárias:**
     - **Recomendação 01 (Policiamento Noturno em Pistas Simples no Norte/Nordeste):** segmento com `19,3%` de letalidade (`RR 3,16x`), com botão `Explorar recorte` que aplica automaticamente o filtro correspondente na Aba 2.
     - **Recomendação 02 (Contenção de Ultrapassagens em Pista Simples):** colisão frontal em pista simples com `31,4%` de letalidade (`2.668` óbitos, `26,1%` do total da PRF), com atalho para a decomposição SHAP na Aba 6.
     - **Recomendação 03 (Travessia Rural de Pedestres e Faixas para Pesados):** atropelamento rural (`36,7%` letal) e caminhão em pista simples rural (`11,4%` letal).
  3. **Gráfico de Estabilidade Temporal (2024 vs. 2025):** compara lado a lado as taxas de letalidade de cada segmento crítico nos dois anos, demonstrando invariância temporal.
  4. **Painel de Contrapontos Empíricos:** documenta três achados contraintuitivos provados estatisticamente: Chuva/Neblina (`RR 0,88x`, menor letalidade por redução de velocidade), Feriados Nacionais (`p = 0,21`, sem diferença significativa em relação aos dias comuns, enquanto fins de semana atingem `8,41%`) e Motocicletas (`OR Bruto 0,94 -> CMH 1,28`, revelando `+28%` de risco fatal quando controlado por zona urbana/rural).

### 2.2. Aba 2 — Explorador Multidimensional

![Aba 2 — Explorador Multidimensional](prints/02_explorador_multidimensional.png)

- **Objetivo:** permitir filtragem multidimensional em tempo real sobre os `145.342` acidentes sem latência de servidor, alimentada pelos cubos pré-agregados em `dados_dashboard.py`.
- **Componentes Interativos:**
  1. **Botões de Recorte Rápido com Realce Ativo:** `Base Completa`, `Pista Simples + Noite + N/NE`, `Região Nordeste`, `Pedestre Noturno` e `Caminhão Rural`. Ao clicar em qualquer botão, ele recebe destaque azul ativo, atualiza os 6 menus seletores abaixo e recalcula todos os KPIs e gráficos.
  2. **6 Filtros Cruzados Combináveis:** Ano (`2024`, `2025` ou ambos), Região (incluindo agrupamento `Norte + Nordeste`), Tipo de Pista, Turno, Zona (Rural/Urbana) e Envolvido (Pedestre, Caminhão, Motocicleta).
  3. **Recálculo Estatístico Instantâneo:** atualiza o número de ocorrências no subconjunto, total de óbitos, **Taxa de Letalidade com Intervalo de Confiança de Wilson a 95%** e **Risco Relativo (RR)** frente à média nacional (`7,05%`).
  4. **4 Gráficos Sincronizados:** Ranking por UF (Top 10 no recorte), Curva Horária ("Efeito Tesoura" 0h–23h comparando volume vs. letalidade), Letalidade por Tipo de Acidente e Letalidade por Grupo de Causa / Top BRs.

### 2.3. Aba 3 — Engenharia de Dados

![Aba 3 — Engenharia de Dados](prints/03_engenharia_dados.png)

- **Objetivo:** apresentar de forma transparente e auditável o funil de limpeza, integração, tratamento de inconsistências, detecção de outliers e prevenção de vazamento de dados.
- **Componentes Interativos:**
  1. **Stepper Interativo das 8 Etapas do Pipeline (`01` a `08`):** clicar em qualquer etapa destaca o cartão selecionado e exibe a evolução exata de dimensionalidade (`145.731 x 30` -> integração com `391.077` envolvidos -> remoção de `389` registros fora de escopo -> `145.342 x 42` na matriz final de modelagem, com **retenção de `99,73%`**).
  2. **Gráfico de Saneamento de Valores Ausentes e Inválidos:** mostra o percentual de registros afetados antes do tratamento em cada tabela (`pessoas` e `ocorrencias`), destacando a anulação de `20.841` idades impossíveis e `35.155` anos de fabricação inválidos (`0`, `1900` ou futuros).
  3. **Tabela de Outliers por Regra IQR:** exibe `Q1–Q3`, limite superior, valor máximo real (como engavetamento com `82` veículos) e percentual de outliers nas 4 variáveis numéricas, justificando a **preservação integral dos registros** acompanhada das 4 flags binárias `*_outlier`.
  4. **Resumo de Blindagem contra Vazamento (Data Leakage) e Desbalanceamento:** documenta a exclusão das 8 variáveis pós-evento (`mortos`, `feridos_graves`, `ilesos`, `classificacao_acidente`, etc.) e a razão de desbalanceamento de `13,2 : 1` (`7,05%` fatais).

### 2.4. Aba 4 — Análise Estatística

![Aba 4 — Análise Estatística](prints/04_analise_estatistica.png)

- **Objetivo:** consolidar os testes de hipótese (Qui-quadrado de Pearson, Mann-Whitney U, correção de Holm-Bonferroni) e a análise estratificada de Cochran-Mantel-Haenszel (CMH).
- **Componentes Interativos:**
  1. **Forest Plot Interativo dos 13 Fatores de Risco Binários:** permite alternar entre o modo **`IC 95% Geral`** e o modo **`2024 vs. 2025`** (comparando a replicação do Risco Relativo em cada ano).
  2. **Gráfico de Controle de Confusão (Cochran-Mantel-Haenszel — CMH):** compara o Risco Relativo bruto com o RR ajustado por estratos, provando que de `87%` a `97%` do efeito dos fatores principais é intrínseco.
  3. **Mapa de Calor Dia da Semana x Faixa Horária:** matriz `7 x 4` colorida por intensidade de letalidade, evidenciando o pico nas madrugadas (`12,1%` a `13,2%`) e noites de fim de semana (`11,4%` a `11,5%`).
  4. **Painel de Veredito das 9 Hipóteses (`H1` a `H9`):** cartões sintetizando o status de cada hipótese testada no projeto.

### 2.5. Aba 5 — Modelagem Preditiva

![Aba 5 — Modelagem Preditiva](prints/05_modelagem_preditiva.png)

- **Objetivo:** demonstrar o rigor da validação temporal (treino em `73.006` acidentes de 2024 com 5-fold CV e avaliação cega nos `72.336` acidentes de 2025) e permitir simular o ponto de operação dos modelos.
- **Componentes Interativos:**
  1. **Seletor de Cenário (`Cenário A · Triagem Pós-Sinistro` vs. `Cenário B · Risco Estrutural`):** alterna entre o modelo pós-sinistro (`ROC-AUC 0,837`, `PR-AUC 0,351`) e o modelo estritamente pré-acidente (`ROC-AUC 0,715`, `PR-AUC 0,168`).
  2. **Simulador Interativo de Limiar de Decisão (`0,02` a `0,90`):** recalcula instantaneamente *Precision*, *Recall*, *F1-Score*, volume de alertas acionados e os 4 quadrantes da **Matriz de Confusão (`TP`, `FP`, `FN`, `TN`)** nos `72.336` acidentes de 2025.
  3. **Benchmark dos Ajustes (2024) e Curva de Calibração (2025):** compara Regressão Logística, Random Forest e XGBoost e exibe a calibração probabilística (*Brier Score* de `0,053` no Cenário A e `0,063` no Cenário B).

### 2.6. Aba 6 — Explicabilidade & Risco (TreeSHAP)

![Aba 6 — Explicabilidade & Risco](prints/06_explicabilidade_risco.png)

- **Objetivo:** abrir a caixa-preta do XGBoost via valores exatos **TreeSHAP** no conjunto de teste de 2025 e traduzir as predições em ferramentas operacionais.
- **Componentes Interativos:**
  1. **Simulador Operacional da Curva de Ganho (Lift `1%` a `50%`):** permite escolher a capacidade de cobertura da PRF (`Top 5%`, `Top 10%`, `Top 20%`, `Top 30%`) e visualizar quantos óbitos de 2025 seriam cobertos (em **Top 10%**, o Cenário A cobre **`50,74%` das mortes** com `Lift 5,07x` e o Cenário B cobre **`26,31%`** com `Lift 2,63x`).
  2. **Importância Global TreeSHAP e Agrupamento por Família:** alterna entre `Cenário A` e `Cenário B`.
  3. **Estudo de Caso Real de 2025 (`BR-135, km 314, MA`):** decompõe em log-odds um acidente fatal real ocorrido às 4h da madrugada em pista simples rural no Maranhão (`42%` no Cenário B -> `90%` no Cenário A).
  4. **Simulador Interativo de Risco por Acidente:** calculadora interativa com 9 fatores que soma os efeitos marginais TreeSHAP em log-odds e exibe a probabilidade estimada de óbito e o multiplicador de chance frente à média nacional.

## 3. Comandos de Execução

```powershell
# 1. Atualizar o pacote JSON consolidado (454 KB):
python -m src.p5_integracao.dados_dashboard

# 2. Compilar o painel HTML autossuficiente:
python -m src.p5_integracao.gerar_dashboard

# 3. Gerar novamente os 6 prints em alta resolução:
python -m src.p5_integracao.gerar_guia_prints

# 4. Iniciar o servidor web local na porta 8501:
python -m src.p5_integracao.servidor

# 5. Executar a suíte de testes automatizados:
python -m unittest tests/test_dashboard_p5.py -v
```
