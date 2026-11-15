# Roteiro e Respostas da Apresentação Técnica (15 Minutos)
**Projeto Final de Ciência de Dados — Instituto de Computação (UFAL)**  
**Tema:** Diagnóstico, Modelagem Preditiva e Priorização de Risco de Severidade em Acidentes nas Rodovias Federais Brasileiras (PRF 2024–2025)  
**Equipe:** Davi Celestino, João Tenório, Larissa Ferreira, Otávio Joshua e Victor André  
**Orientador:** Prof. Bruno A. Pimentel  

---

## Respostas Técnicas Diretas aos 7 Tópicos Obrigatórios

### 1. Base Utilizada
- **Fonte Oficial:** Portal de Dados Abertos da Polícia Rodoviária Federal (PRF — Ministério da Justiça e Segurança Pública), referente ao biênio **2024–2025**.
- **Estrutura em Dois Níveis Granulares:**
  1. **Base de Ocorrências (`datatran2024.csv` e `datatran2025.csv`):** 145.731 registos brutos no nível do evento (localização geográfica, BR, km, UF, município, data, hora, condição meteorológica, tipo de pista, traçado da via, causa e tipo de acidente).
  2. **Base de Envolvidos (`acidentes2024.csv` e `acidentes2025.csv`):** 391.077 registos no nível de pessoa/veículo (tipo de veículo, ano de fabricação, idade, sexo e condição física dos envolvidos).
- **Volume Final Auditado:** **145.342 sinistros válidos** (73.013 em 2024 e 72.329 em 2025), envolvendo **391.077 pessoas** em **27 UFs** e **1.943 municípios**, totalizando **10.240 acidentes com vítimas fatais** (**7,05%** de taxa de letalidade média) e **12.160 óbitos** *in loco*.

---

### 2. Preparação dos Dados (Engenharia de Dados e Pré-processamento)
O pipeline determinístico foi organizado em 4 etapas auditáveis (`src/p1_pre_processamento/`):
1. **Integração Relacional Determinística (`I01–I03`):**
   - Agregação dos 391.077 registos individuais por `id` do acidente, criando **+8 variáveis de composição veicular e vulnerabilidade humana** (`tem_pedestre`, `tem_motocicleta`, `tem_pesado`, `tem_bicicleta`, `idade_media_condutores`, `idade_media_veiculos`, `prop_sexo_masculino`, `total_envolvidos_pes`), sem perda de ocorrências (`0` órfãos).
   - Enriquecimento externo com o calendário oficial de feriados nacionais (`eh_feriado`, **3,67%** da base) e macrorregião geográfica do IBGE (`regiao`).
2. **Saneamento e Expurgo de Escopo (`D01–D07`):**
   - **Expurgo de Escopo (`D02`):** Remoção de **389 registos** classificados como *"Suicídio (presumido)"* (377) ou *"Sinistro pessoal de trânsito"* (20), que continham 195 óbitos não decorrentes de falha viária ou de condução.
   - **Padronização de Nulos Semânticos (`D04`):** Unificação de **2.291 células** preenchidas como `"Ignorado"`, `"Não Informado"` ou `"NA"` para `NaN` explícito.
   - **Anulação de Erros de Digitação (`D05–D06`):** Idades impossíveis (até `2024 anos` e `20.421` condutores com idade `0`, código operacional da PRF para não informado) e `35.155` anos de fabricação iguais a `0`, `1900` ou futuros foram convertidos em `NaN` antes da agregação, preservando o registo do acidente.
   - **Validação Geodésica (`D07`):** Preservação de **593 latitudes positivas** após comprovação de que pertenciam a trechos reais ao norte da Linha do Equador (`RR`, `AP`, `AM`, `PA`).
3. **Sinalização de Outliers de Cauda Longa (`O01`):**
   - Em vez de truncar engavetamentos reais (até 82 veículos num único evento), foram criadas **4 flags binárias de cauda extrema** pelo critério de Tukey ($\text{IQR}$).
4. **Prevenção Estrita de *Data Leakage* (`S01`):**
   - Remoção de **8 colunas pós-evento** que vazariam a variável-alvo (`mortos`, `feridos_graves`, `feridos_leves`, `ilesos`, `ignorados`, `feridos`, `classificacao_acidente`), reduzindo a base de 63 colunas intermediárias para **42 variáveis estritamente ex-ante** face ao desfecho fatal (`alvo_fatal` $\in \{0, 1\}$).

---

### 3. Métodos e Modelos Aplicados
1. **Inferência Estatística Não-Paramétrica (`src/p2_eda_estatistica/`):**
   - **Intervalos de Confiança de Wilson (95%)** para proporções binomiais e **Risco Relativo ($\text{RR}$)** em relação à letalidade basal de $7{,}05\%$.
   - **Teste Qui-Quadrado de Independência ($\chi^2$)** acompanhado do tamanho de efeito **$V$ de Cramér** (essencial porque em $N = 145.342$ qualquer diferença trivial gera $p < 0{,}001$).
   - **Teste U de Mann-Whitney** e correlação de **Spearman ($\rho$)** para variáveis numéricas fortemente assimétricas.
2. **Modelagem Preditiva Supervisionada em Duplo Cenário (`src/p3_modelagem/`):**
   - **Cenário A (Ex-Ante Estrito — Planejamento Estratégico, 24 features):** Utiliza apenas variáveis conhecidas *antes* do acidente ocorrer (geometria da pista, perfil, horário, dia, clima, UF, BR). Apoia alocação preventiva de viaturas e obras do DNIT.
   - **Cenário B (Operacional — Triagem de Resgate, 34 features):** Adiciona a dinâmica do sinistro comunicada no chamado de emergência (tipo de colisão, presença de pedestre/moto/caminhão, idade da frota). Apoia o despacho imediato de suporte avançado (UTI móvel/aéreo).
   - **Três Famílias de Algoritmos Comparadas:**
     1. **Regressão Logística (`class_weight='balanced'`, penalização $L_2$):** Baseline linear interpretável.
     2. **Random Forest (`class_weight='balanced_subsample'`):** Ensemble de árvores independentes via *bagging*.
     3. **HistGradientBoostingClassifier (inspirado no LightGBM):** Ensemble sequencial de árvores por *gradient boosting* sobre histogramas, com suporte nativo a valores ausentes e interações não-lineares de alta ordem.
3. **Explicabilidade de IA (`src/p4_explicabilidade/`):**
   - Decomposição aditiva exata via **TreeSHAP (Valores de Shapley)** para explicar tanto o impacto global das variáveis quanto cada alerta individual.

---

### 4. Métricas e Estratégia de Avaliação Utilizadas
- **Por que NÃO usar Acurácia convencional?** Como a classe positiva (`alvo_fatal = 1`) representa **7,05%** da base (desbalanceamento de $1 : 13{,}2$), um classificador trivial que previsse *"não-fatal"* para todos os casos teria **92,95% de acurácia** e **0% de utilidade prática** (zero mortes detectadas).
- **Métricas Técnicas Adotadas:**
  - **PR-AUC (*Precision-Recall AUC*):** Métrica principal para classes raras, avaliando o compromisso direto entre precisão e revocação sem inflação pelos verdadeiros negativos.
  - **ROC-AUC:** Capacidade global de ordenação de risco.
  - **F1-Score, Recall (Sensibilidade) e Precisão:** Avaliados em três limiares de decisão ($\tau = 0{,}50$ padrão, $\tau_{F1}$ que maximiza F1 e $\tau_J$ pelo **Índice $J$ de Youden**, que equilibra sensibilidade + especificidade).
  - **Brier Score:** Qualidade da calibração probabilística das previsões ($\text{BS} = 0{,}0495$).
- **Métrica Executiva de Negócio:**
  - **Curva de Ganho Acumulado e *Lift* nos Top-5%, Top-10% e Top-20%:** Mede quantos acidentes fatais reais são capturados quando a PRF fiscaliza apenas a fração mais crítica dos alertas.
- **Estratégia de Validação (Holdout Temporal Estrito + CV Estratificado):**
  - **Treino e Validação Interna (Ano de 2024 — 73.013 acidentes):** Validação cruzada estratificada de **5-Folds** (`StratifiedKFold`) combinada com `RandomizedSearchCV` para ajuste de hiperparâmetros.
  - **Teste Cego Futuro (Ano de 2025 — 72.329 acidentes):** Avaliação *out-of-time* um ano à frente, simulando a operação real do modelo em produção e testando a resistência a *concept drift*.

---

### 5. Resultados Obtidos (Estatística, Machine Learning e SHAP)
1. **Descobertas Estatísticas de Causa Raiz:**
   - **Geometria + Tipologia ($\chi^2 = 9.013{,}4$; $p < 10^{-300}$; $V = 0{,}249$):** Colisões frontais são apenas **6,85%** dos acidentes, mas respondem por **26,11% de todas as mortes** (3.621 óbitos). Em **pista simples**, a letalidade da colisão frontal atinge **29,29%** ($\text{RR} = 4{,}16\times$ a média nacional).
   - **Vulnerabilidade Rural ($\chi^2 = 3.257{,}3$; $p < 10^{-300}$; $V = 0{,}150$):** O atropelamento de pedestres tem letalidade média de **28,25%**, subindo para **36,69% na zona rural** ($\text{RR} = 5{,}21\times$ — 1 morte a cada 2,7 ocorrências).
   - **Paradoxo Climático e Escuridão:** **67,4% dos acidentes fatais ocorrem sob céu claro**, provando que o excesso de velocidade em tempo bom e a escuridão noturna em pista simples (**15,24% de letalidade**, $\text{RR} = 2{,}16\times$) superam o efeito da chuva.
   - **Assimetria Regional e Idade da Frota:** Norte (**10,88%**) e Nordeste (**10,77%**) têm letalidade **78% superior** ao Sul (**6,03%**), sendo **Alagoas o 4º estado mais letal do país (11,48%)**. Veículos em acidentes fatais são significativamente mais antigos (mediana de **11,5 anos** vs. **9,5 anos**, Mann-Whitney $p = 1{,}78 \times 10^{-145}$).
2. **Desempenho dos Modelos no Teste Temporal Cego (2025):**
   - O **HistGradientBoosting** venceu nos dois cenários e manteve estabilidade total entre 2024 e 2025 ($\text{SD}_{\text{CV}} \le 0{,}0023$):
     - **Cenário A (Ex-Ante):** `ROC-AUC = 0,7282` e `PR-AUC = 0,1924` (**2,73x acima** do baseline aleatório de `0,0705`).
     - **Cenário B (Operacional):** `ROC-AUC = 0,8393`, `PR-AUC = 0,3683`, `F1 = 0,4008` (em $\tau_{F1} = 0{,}18$) e **Recall de 76,65%** no limiar de Youden ($\tau_J = 0{,}08$), detectando **3.872 dos 5.052 acidentes fatais** de 2025.
3. **Eficiência Operacional (Curva de Ganho / Lift em 2025):**
   - Ao priorizar os **Top-10%** de maior risco, a PRF captura **40,86% de todos os óbitos** ($\text{Lift} = 4{,}09\times$).
   - Ao priorizar os **Top-20%** de maior risco, captura **61,60% de todas as mortes** (**3.112 de 5.052 acidentes fatais**), quadruplicando a eficiência por viatura empenhada.
4. **Explicabilidade SHAP:**
   - No Cenário A, os maiores motores ex-ante são **fase do dia/noite** ($|\text{SHAP}| = 0{,}310$), **tipo de pista simples** ($0{,}285$), **zona rural** ($0{,}242$) e **região N/NE** ($0{,}195$).
   - No Cenário B, lideram **tipo de acidente** ($|\text{SHAP}| = 0{,}536$), **horário noturno** ($0{,}310$), **traçado/perfil viário** ($0{,}245$) e **presença de pedestre** ($0{,}213$).

---

### 6. Limitações do Estudo
1. **Ausência de Volume Diário Médio de Tráfego (VDM/DNIT):** A base da PRF regista apenas os sinistros ocorridos, sem o denominador de fluxo horário de veículos passantes em cada quilómetro, medindo a letalidade condicional ao acidente ($P(\text{Fatal} \mid \text{Acidente})$).
2. **Viés de Subnotificação de Sinistros Leves (e-DAT):** Acidentes apenas com danos materiais podem ser registados online pelo próprio condutor (e-DAT) e não entram na base presencial de atendimento da PRF, o que eleva a proporção aparente de casos graves em regiões mais remotas.
3. **Janela Temporal do Desfecho (*In Loco*):** A PRF contabiliza o óbito constatado no local ou durante o atendimento inicial; vítimas que falecem dias depois em unidades hospitalares (até 30 dias segundo a OMS/DATASUS) permanecem como *"feridos graves"* na base policial.
4. **Falsos Negativos Residuais do Modelo:** A auditoria de erros revelou que os falsos negativos concentram-se em quedas isoladas de motocicleta durante o dia em pista dupla no Sudeste/Sul (contexto ambiental benigno onde a fatalidade decorre de choque contra elemento fixo ou ausência de capacete).

---

### 7. Justificativa da Decisão Final (3 Recomendações Acionáveis com Meta e KPI)
As decisões propostas não partem de intuição, mas da convergência entre **Testes de Hipótese ($p < 10^{-300}$)**, **Curva de Ganho do Modelo (`Lift = 4,09x`)** e **Valores SHAP**:

| Decisão Recomendada | Evidência Quantitativa nos Dados | Ação Prática Proposta | Prazo, Indicador (KPI) e Meta de Sucesso |
| :--- | :--- | :--- | :--- |
| **1. Fiscalização Noturna Direcionada no Norte e Nordeste (PRF)** | Pistas simples à noite (`18h–05h`) no N/NE são apenas **7,12%** dos acidentes do país, mas concentram **19,35% de todas as mortes** (letalidade de **19,16%**, $\text{RR} = 2{,}72\times$). | Realocar **60% do efetivo de ronda noturna e radares móveis** para os top-20% segmentos críticos (`BR-101`, `BR-116`, `BR-316`) entre 18h e 05h. | **Prazo:** 6 meses.<br>**KPI:** Taxa de acidentes fatais noturnos por 1.000 ocorrências.<br>**Meta:** Redução $\ge 15\%$ nos trechos priorizados (~300 vidas preservadas/biênio). |
| **2. Engenharia Viária Anti-Colisão Frontal em Pista Simples (DNIT)** | Colisões frontais representam **6,85%** dos sinistros, mas causam **26,11% dos acidentes fatais** (3.621 mortos). Em pista simples, a letalidade atinge **29,29%** ($\text{RR} = 4{,}16\times$, $V = 0{,}249$). | Implantar **barreiras rígidas (*New Jersey*), terceiras faixas de ultrapassagem e tachões refletivos** nos 100 segmentos de pista simples que acumulam 42% das colisões frontais. | **Prazo:** 12 meses.<br>**KPI:** Taxa de colisões frontais por 100 milhões de veículos-km.<br>**Meta:** Redução de **20%** nas colisões frontais nos segmentos intervindos. |
| **3. Travessia Segura e Iluminação para Pedestres Rurais (DNIT / Municípios)** | Atropelamentos têm **28,25%** de letalidade média, saltando para **36,69% na zona rural** ($\text{RR} = 5{,}21\times$ — 1 óbito a cada 2,7 acidentes). | Instalar **iluminação LED autônoma (solar), travessias elevadas/passarelas e redutores eletrônicos (`50 km/h`)** nos 50 trechos rurais com maior histórico de atropelamentos. | **Prazo:** 12 meses.<br>**KPI:** Taxa de letalidade em atropelamentos rurais.<br>**Meta:** Reduzir a letalidade rural de **36,7% para abaixo de 25,0%**. |