"""Gerador do Dashboard Interativo HTML autossuficiente.

Constrói uma aplicação web interativa em arquivo único (``reports/p5_dashboard/dashboard_prf.html``)
com visual executivo, filtros multidimensionais em tempo real sobre os 145.342 acidentes da PRF
(2024–2025), simulador de limiar e matriz de confusão (2025), simulador operacional da curva de
ganho (Lift), explicabilidade TreeSHAP e calculadora de risco.

Executar na raiz do repositório:
    python -m src.p5_integracao.gerar_dashboard
"""

from __future__ import annotations

import argparse
from pathlib import Path

from src.p5_integracao.dados_dashboard import RAIZ_REPOSITORIO, salvar_dados_json

SAIDA_HTML_PADRAO = RAIZ_REPOSITORIO / "reports" / "p5_dashboard" / "dashboard_prf.html"
SAIDA_JSON_PADRAO = RAIZ_REPOSITORIO / "reports" / "p5_dashboard" / "dados_dashboard.json"


TEMPLATE_HTML = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>PRF 2024–2025 · Painel Analítico de Segurança Viária</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  <style>
    * { box-sizing: border-box; }
    .nav-tab {
      transition: all 0.16s ease;
      border-bottom: 2px solid transparent;
    }
    .nav-tab.active {
      color: var(--primary);
      border-bottom-color: var(--primary);
      font-weight: 600;
    }
    .pill-btn {
      transition: all 0.15s ease;
      background-color: var(--background);
      color: var(--muted-foreground);
      border: 1px solid var(--border);
    }
    .pill-btn:hover {
      color: var(--foreground);
      border-color: var(--muted-foreground);
    }
    .pill-btn.active {
      background-color: var(--primary);
      color: var(--primary-foreground);
      border-color: var(--primary);
      font-weight: 600;
      box-shadow: 0 1px 4px rgba(0, 0, 0, 0.15);
    }
    .step-card {
      transition: all 0.15s ease;
      background-color: var(--background);
      border: 1px solid var(--border);
    }
    .step-card:hover {
      border-color: var(--muted-foreground);
    }
    .step-card.active {
      background-color: var(--secondary);
      border-color: var(--primary);
      box-shadow: inset 0 0 0 1px var(--primary);
    }
    .check-pill {
      transition: all 0.14s ease;
      background-color: var(--background);
      border: 1px solid var(--border);
    }
    .check-pill:has(input:checked) {
      border-color: var(--primary);
      background-color: var(--secondary);
      color: var(--foreground);
      font-weight: 500;
    }
    input[type="range"] {
      accent-color: var(--primary);
    }
    ::-webkit-scrollbar {
      width: 6px;
      height: 6px;
    }
    ::-webkit-scrollbar-thumb {
      background: var(--border);
      border-radius: 3px;
    }
  </style>
</head>
<body class="bg-[var(--background)] text-[var(--foreground)] antialiased m-0 p-0 selection:bg-[var(--primary)] selection:text-[var(--primary-foreground)]">

  <!-- Header -->
  <header class="sticky top-0 z-30 bg-[var(--card)]/95 backdrop-blur border-b border-[var(--border)] px-5 pt-3.5 pb-0">
    <div class="max-w-7xl mx-auto flex flex-col gap-3">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div class="flex items-center gap-3">
          <div class="w-8 h-8 rounded-md bg-[var(--primary)] text-[var(--primary-foreground)] flex items-center justify-center font-mono font-bold text-xs tracking-wider">
            PRF
          </div>
          <div>
            <div class="flex items-center gap-2.5 flex-wrap">
              <h1 class="text-sm sm:text-base font-bold tracking-tight text-[var(--foreground)] m-0">
                Letalidade em Acidentes nas Rodovias Federais Brasileiras (2024–2025)
              </h1>
              <span class="px-2 py-0.5 text-xs rounded bg-[var(--secondary)] text-[var(--secondary-foreground)] font-medium">
                UFAL · Instituto de Computação
              </span>
            </div>
            <p class="text-xs text-[var(--muted-foreground)] m-0 mt-0.5 font-mono">
              145.342 ocorrências · 391.077 envolvidos · 10.240 acidentes fatais (7,05%) · Validação Temporal 2024 → 2025
            </p>
          </div>
        </div>

        <button id="btnThemeToggle" onclick="toggleStandaloneTheme()" class="hidden px-3 py-1.5 rounded-md text-xs font-medium border border-[var(--border)] bg-[var(--background)] text-[var(--foreground)] hover:bg-[var(--secondary)] cursor-pointer">
          Alternar Tema
        </button>
      </div>

      <!-- Clean Tab Bar -->
      <nav class="flex items-center gap-5 overflow-x-auto" role="tablist">
        <button onclick="switchTab('visao')" id="tab-btn-visao" class="nav-tab active py-2.5 text-xs whitespace-nowrap cursor-pointer bg-transparent">
          Visão Executiva
        </button>
        <button onclick="switchTab('explorador')" id="tab-btn-explorador" class="nav-tab py-2.5 text-xs whitespace-nowrap cursor-pointer bg-transparent text-[var(--muted-foreground)] hover:text-[var(--foreground)]">
          Explorador Multidimensional
        </button>
        <button onclick="switchTab('engenharia')" id="tab-btn-engenharia" class="nav-tab py-2.5 text-xs whitespace-nowrap cursor-pointer bg-transparent text-[var(--muted-foreground)] hover:text-[var(--foreground)]">
          Engenharia de Dados
        </button>
        <button onclick="switchTab('estatistica')" id="tab-btn-estatistica" class="nav-tab py-2.5 text-xs whitespace-nowrap cursor-pointer bg-transparent text-[var(--muted-foreground)] hover:text-[var(--foreground)]">
          Análise Estatística
        </button>
        <button onclick="switchTab('modelagem')" id="tab-btn-modelagem" class="nav-tab py-2.5 text-xs whitespace-nowrap cursor-pointer bg-transparent text-[var(--muted-foreground)] hover:text-[var(--foreground)]">
          Modelagem Preditiva
        </button>
        <button onclick="switchTab('explicabilidade')" id="tab-btn-explicabilidade" class="nav-tab py-2.5 text-xs whitespace-nowrap cursor-pointer bg-transparent text-[var(--muted-foreground)] hover:text-[var(--foreground)]">
          Explicabilidade & Simulador
        </button>
      </nav>
    </div>
  </header>

  <!-- Main Content -->
  <main class="max-w-7xl mx-auto px-5 py-5 space-y-5">

    <!-- ==================== TAB 1: VISÃO EXECUTIVA ==================== -->
    <div id="tab-visao" class="tab-pane space-y-5">
      <!-- KPI Strip -->
      <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
        <div class="p-3.5 rounded-lg bg-[var(--card)] border border-[var(--border)]">
          <div class="text-xs text-[var(--muted-foreground)]">Base Tratada</div>
          <div class="text-xl font-bold font-mono tabular-nums mt-1">145.342</div>
          <div class="text-xs text-[var(--muted-foreground)] mt-0.5">99,73% retidos do bruto</div>
        </div>
        <div class="p-3.5 rounded-lg bg-[var(--card)] border border-[var(--border)]">
          <div class="text-xs text-[var(--muted-foreground)]">Acidentes Fatais</div>
          <div class="text-xl font-bold font-mono tabular-nums text-[var(--error)] mt-1">10.240</div>
          <div class="text-xs text-[var(--muted-foreground)] mt-0.5">5.136 (24) · 5.104 (25)</div>
        </div>
        <div class="p-3.5 rounded-lg bg-[var(--card)] border border-[var(--border)]">
          <div class="text-xs text-[var(--muted-foreground)]">Taxa de Letalidade</div>
          <div class="text-xl font-bold font-mono tabular-nums mt-1">7,05%</div>
          <div class="text-xs text-[var(--muted-foreground)] mt-0.5">IC 95%: 6,92% – 7,18%</div>
        </div>
        <div class="p-3.5 rounded-lg bg-[var(--card)] border border-[var(--border)]">
          <div class="text-xs text-[var(--muted-foreground)]">Letalidade Alagoas</div>
          <div class="text-xl font-bold font-mono tabular-nums text-[var(--warning)] mt-1">12,79%</div>
          <div class="text-xs text-[var(--muted-foreground)] mt-0.5">1,8× a média nacional</div>
        </div>
        <div class="p-3.5 rounded-lg bg-[var(--card)] border border-[var(--border)]">
          <div class="text-xs text-[var(--muted-foreground)]">Top 10% Risco (Mod. A)</div>
          <div class="text-xl font-bold font-mono tabular-nums text-[var(--primary)] mt-1">50,7%</div>
          <div class="text-xs text-[var(--muted-foreground)] mt-0.5">das mortes (Lift 5,1×)</div>
        </div>
        <div class="p-3.5 rounded-lg bg-[var(--card)] border border-[var(--border)]">
          <div class="text-xs text-[var(--muted-foreground)]">Top 10% Risco (Mod. B)</div>
          <div class="text-xl font-bold font-mono tabular-nums text-[var(--success)] mt-1">26,3%</div>
          <div class="text-xs text-[var(--muted-foreground)] mt-0.5">só local e hora (Lift 2,6×)</div>
        </div>
      </div>

      <!-- 3 Strategic Recommendations -->
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] flex flex-col justify-between space-y-3">
          <div class="space-y-2">
            <div class="flex items-center justify-between">
              <span class="text-xs font-semibold uppercase tracking-wider text-[var(--primary)]">01 · Fiscalização Direcionada</span>
              <span class="px-2 py-0.5 rounded text-xs font-mono font-bold bg-[var(--error)]/15 text-[var(--error)]">RR 3,16×</span>
            </div>
            <h3 class="text-sm font-bold m-0">Pista Simples + Noite/Madrugada + Norte/Nordeste</h3>
            <p class="text-xs text-[var(--muted-foreground)] m-0 leading-relaxed">
              Representa <strong>7,1% dos acidentes</strong> (10.294), mas concentra <strong>19,4% das mortes</strong> (1.988), com letalidade de <strong>19,3%</strong>.
            </p>
            <div class="pt-2 border-t border-[var(--card-border)] text-xs space-y-1">
              <div><span class="text-[var(--muted-foreground)]">Ação:</span> Fiscalização noturna (18h–5h) de ultrapassagem e alcoolemia.</div>
              <div><span class="text-[var(--muted-foreground)]">Métrica:</span> Taxa fatal no segmento (base: 19,3%) vs. controle.</div>
            </div>
          </div>
          <button onclick="applyPresetFilter('alvo_prioritario')" class="w-full py-1.5 rounded text-xs font-medium border border-[var(--border)] bg-[var(--background)] hover:bg-[var(--secondary)] text-[var(--foreground)] transition cursor-pointer">
            Filtrar segmento no Explorador →
          </button>
        </div>

        <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] flex flex-col justify-between space-y-3">
          <div class="space-y-2">
            <div class="flex items-center justify-between">
              <span class="text-xs font-semibold uppercase tracking-wider text-[var(--warning)]">02 · Intervenção Viária</span>
              <span class="px-2 py-0.5 rounded text-xs font-mono font-bold bg-[var(--error)]/15 text-[var(--error)]">RR 5,67×</span>
            </div>
            <h3 class="text-sm font-bold m-0">Colisão Frontal em Pista Simples</h3>
            <p class="text-xs text-[var(--muted-foreground)] m-0 leading-relaxed">
              Apenas <strong>5,9% dos acidentes</strong> (8.504), mas responde por <strong>26,1% de todas as mortes</strong> (2.668), com letalidade de <strong>31,4%</strong>.
            </p>
            <div class="pt-2 border-t border-[var(--card-border)] text-xs space-y-1">
              <div><span class="text-[var(--muted-foreground)]">Ação:</span> Separadores centrais, faixas de ultrapassagem e sinalização refletiva.</div>
              <div><span class="text-[var(--muted-foreground)]">Métrica:</span> Colisões frontais fatais por km tratado vs. controle.</div>
            </div>
          </div>
          <button onclick="applyPresetFilter('pista_simples')" class="w-full py-1.5 rounded text-xs font-medium border border-[var(--border)] bg-[var(--background)] hover:bg-[var(--secondary)] text-[var(--foreground)] transition cursor-pointer">
            Filtrar Pista Simples no Explorador →
          </button>
        </div>

        <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] flex flex-col justify-between space-y-3">
          <div class="space-y-2">
            <div class="flex items-center justify-between">
              <span class="text-xs font-semibold uppercase tracking-wider text-[var(--error)]">03 · Proteção de Vulneráveis</span>
              <span class="px-2 py-0.5 rounded text-xs font-mono font-bold bg-[var(--error)]/15 text-[var(--error)]">RR 4,58×</span>
            </div>
            <h3 class="text-sm font-bold m-0">Atropelamento de Pedestres</h3>
            <p class="text-xs text-[var(--muted-foreground)] m-0 leading-relaxed">
              Envolve <strong>4,2% dos acidentes</strong> (6.156) e <strong>16,9% das mortes</strong> (1.726). Letalidade de <strong>28,0%</strong> (chegando a <strong>36,7%</strong> em área rural).
            </p>
            <div class="pt-2 border-t border-[var(--card-border)] text-xs space-y-1">
              <div><span class="text-[var(--muted-foreground)]">Ação:</span> Iluminação, travessias elevadas/passarelas e redução de velocidade.</div>
              <div><span class="text-[var(--muted-foreground)]">Métrica:</span> Mortes por atropelamento nos trechos tratados.</div>
            </div>
          </div>
          <button onclick="applyPresetFilter('pedestre_noturno')" class="w-full py-1.5 rounded text-xs font-medium border border-[var(--border)] bg-[var(--background)] hover:bg-[var(--secondary)] text-[var(--foreground)] transition cursor-pointer">
            Filtrar Pedestres à Noite no Explorador →
          </button>
        </div>
      </div>

      <!-- Charts & Counter-intuitive Findings -->
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div class="lg:col-span-7 p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-2">
          <div class="flex items-center justify-between">
            <div>
              <h3 class="text-sm font-bold m-0">Letalidade por Segmento Crítico vs. Hipóteses Descartadas</h3>
              <p class="text-xs text-[var(--muted-foreground)] m-0">Pontos indicam estabilidade entre 2024 e 2025 · Linha tracejada = média (7,05%)</p>
            </div>
          </div>
          <canvas id="canvasVisaoSegmentos" height="260" class="w-full"></canvas>
        </div>

        <div class="lg:col-span-5 p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] flex flex-col justify-between space-y-3">
          <div class="space-y-2.5">
            <h3 class="text-sm font-bold m-0">Hipóteses Descartadas e Variáveis de Confusão</h3>
            <p class="text-xs text-[var(--muted-foreground)] m-0">
              Evidências que evitam alocação ineficiente de recursos:
            </p>
            <div class="space-y-2 text-xs">
              <div class="p-3 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1">
                <div class="flex items-center justify-between font-semibold">
                  <span>Chuva, Garoa ou Neblina</span>
                  <span class="font-mono text-[var(--success)]">6,23% vs. 7,12% seco (RR 0,87×)</span>
                </div>
                <p class="text-[var(--muted-foreground)] m-0">
                  Reduz a letalidade por acidente registrado (SHAP odds ×0,90) devido à redução cautelar de velocidade.
                </p>
              </div>

              <div class="p-3 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1">
                <div class="flex items-center justify-between font-semibold">
                  <span>Feriados Nacionais</span>
                  <span class="font-mono text-[var(--muted-foreground)]">7,67% vs. 7,02% (p = 0,070)</span>
                </div>
                <p class="text-[var(--muted-foreground)] m-0">
                  Efeito estatisticamente não significativo após correção de Holm. O risco concentra-se nos fins de semana comuns à noite (RR 1,30×).
                </p>
              </div>

              <div class="p-3 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1">
                <div class="flex items-center justify-between font-semibold">
                  <span>Paradoxo da Motocicleta</span>
                  <span class="font-mono text-[var(--warning)]">Bruto 0,79× → Controlado 1,49×</span>
                </div>
                <p class="text-[var(--muted-foreground)] m-0">
                  Alto volume de quedas urbanas leves reduz a taxa bruta (6,16%). Controlando por tipo de acidente, área e caminhão (Mantel-Haenszel), o risco sobe para 1,49× (SHAP ×1,57).
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- ==================== TAB 2: EXPLORADOR MULTIDIMENSIONAL ==================== -->
    <div id="tab-explorador" class="tab-pane hidden space-y-4">
      <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 class="text-sm font-bold m-0">Explorador Multidimensional (145.342 Acidentes)</h2>
            <p class="text-xs text-[var(--muted-foreground)] m-0">Recálculo em tempo real de IC 95% de Wilson, Risco Relativo, UF, Horário e Causas</p>
          </div>
          <div class="flex flex-wrap items-center gap-1.5" id="presetBtnGroup">
            <span class="text-xs text-[var(--muted-foreground)] mr-1">Recortes:</span>
            <button id="preset-reset" onclick="applyPresetFilter('reset')" class="pill-btn active px-2.5 py-1 rounded text-xs cursor-pointer">Base Completa</button>
            <button id="preset-alvo_prioritario" onclick="applyPresetFilter('alvo_prioritario')" class="pill-btn px-2.5 py-1 rounded text-xs cursor-pointer">Simples + Noite + N/NE</button>
            <button id="preset-pista_simples" onclick="applyPresetFilter('pista_simples')" class="pill-btn px-2.5 py-1 rounded text-xs cursor-pointer">Pista Simples</button>
            <button id="preset-nordeste" onclick="applyPresetFilter('nordeste')" class="pill-btn px-2.5 py-1 rounded text-xs cursor-pointer">Nordeste</button>
            <button id="preset-pedestre_noturno" onclick="applyPresetFilter('pedestre_noturno')" class="pill-btn px-2.5 py-1 rounded text-xs cursor-pointer">Pedestre Noturno</button>
            <button id="preset-caminhao_rural" onclick="applyPresetFilter('caminhao_rural')" class="pill-btn px-2.5 py-1 rounded text-xs cursor-pointer">Caminhão Rural</button>
          </div>
        </div>

        <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2.5 pt-1">
          <div>
            <label class="block text-xs text-[var(--muted-foreground)] mb-1">Ano</label>
            <select id="fltAno" onchange="onManualFilterChange()" class="w-full px-2.5 py-1.5 rounded text-xs bg-[var(--background)] border border-[var(--border)] text-[var(--foreground)]">
              <option value="all">Todos (2024 + 2025)</option>
              <option value="2024">2024</option>
              <option value="2025">2025</option>
            </select>
          </div>
          <div>
            <label class="block text-xs text-[var(--muted-foreground)] mb-1">Região</label>
            <select id="fltRegiao" onchange="onManualFilterChange()" class="w-full px-2.5 py-1.5 rounded text-xs bg-[var(--background)] border border-[var(--border)] text-[var(--foreground)]">
              <option value="all">Todas as Regiões</option>
              <option value="Norte_Nordeste">Norte + Nordeste</option>
              <option value="Nordeste">Nordeste</option>
              <option value="Norte">Norte</option>
              <option value="Centro-Oeste">Centro-Oeste</option>
              <option value="Sudeste">Sudeste</option>
              <option value="Sul">Sul</option>
            </select>
          </div>
          <div>
            <label class="block text-xs text-[var(--muted-foreground)] mb-1">Tipo de Pista</label>
            <select id="fltPista" onchange="onManualFilterChange()" class="w-full px-2.5 py-1.5 rounded text-xs bg-[var(--background)] border border-[var(--border)] text-[var(--foreground)]">
              <option value="all">Todas as Pistas</option>
              <option value="Simples">Pista Simples</option>
              <option value="Dupla">Pista Dupla</option>
              <option value="Múltipla">Pista Múltipla</option>
            </select>
          </div>
          <div>
            <label class="block text-xs text-[var(--muted-foreground)] mb-1">Turno</label>
            <select id="fltNoturno" onchange="onManualFilterChange()" class="w-full px-2.5 py-1.5 rounded text-xs bg-[var(--background)] border border-[var(--border)] text-[var(--foreground)]">
              <option value="all">Todos (0h–23h)</option>
              <option value="1">Noite / Madrugada (18h–5h)</option>
              <option value="0">Dia (6h–17h)</option>
            </select>
          </div>
          <div>
            <label class="block text-xs text-[var(--muted-foreground)] mb-1">Zona</label>
            <select id="fltRural" onchange="onManualFilterChange()" class="w-full px-2.5 py-1.5 rounded text-xs bg-[var(--background)] border border-[var(--border)] text-[var(--foreground)]">
              <option value="all">Rural + Urbano</option>
              <option value="1">Trecho Rural</option>
              <option value="0">Trecho Urbano</option>
            </select>
          </div>
          <div>
            <label class="block text-xs text-[var(--muted-foreground)] mb-1">Envolvido</label>
            <select id="fltEnvolvido" onchange="onManualFilterChange()" class="w-full px-2.5 py-1.5 rounded text-xs bg-[var(--background)] border border-[var(--border)] text-[var(--foreground)]">
              <option value="all">Todos</option>
              <option value="pedestre">Com Pedestre</option>
              <option value="caminhao">Com Caminhão</option>
              <option value="moto">Com Motocicleta</option>
            </select>
          </div>
        </div>
      </div>

      <!-- Filtered KPIs -->
      <div class="grid grid-cols-2 lg:grid-cols-4 gap-3">
        <div class="p-3.5 rounded-lg bg-[var(--card)] border border-[var(--border)]">
          <div class="text-xs text-[var(--muted-foreground)]">Acidentes no Recorte</div>
          <div id="expKpiAcidentes" class="text-xl font-bold font-mono tabular-nums mt-1">145.342</div>
          <div id="expKpiAcidentesPct" class="text-xs text-[var(--muted-foreground)] mt-0.5">100,0% do total nacional</div>
        </div>
        <div class="p-3.5 rounded-lg bg-[var(--card)] border border-[var(--border)]">
          <div class="text-xs text-[var(--muted-foreground)]">Acidentes Fatais</div>
          <div id="expKpiFatais" class="text-xl font-bold font-mono tabular-nums text-[var(--error)] mt-1">10.240</div>
          <div id="expKpiFataisPct" class="text-xs text-[var(--muted-foreground)] mt-0.5">100,0% das mortes</div>
        </div>
        <div class="p-3.5 rounded-lg bg-[var(--card)] border border-[var(--border)]">
          <div class="text-xs text-[var(--muted-foreground)]">Letalidade (IC 95% Wilson)</div>
          <div id="expKpiTaxa" class="text-xl font-bold font-mono tabular-nums mt-1">7,05%</div>
          <div id="expKpiIC" class="text-xs text-[var(--muted-foreground)] mt-0.5">IC 95%: 6,92% – 7,18%</div>
        </div>
        <div class="p-3.5 rounded-lg bg-[var(--card)] border border-[var(--border)]">
          <div class="text-xs text-[var(--muted-foreground)]">Risco Relativo (vs. Média)</div>
          <div id="expKpiRR" class="text-xl font-bold font-mono tabular-nums text-[var(--primary)] mt-1">1,00×</div>
          <div id="expKpiRRDesc" class="text-xs text-[var(--muted-foreground)] mt-0.5">Referência nacional: 7,05%</div>
        </div>
      </div>

      <!-- 2x2 Charts -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-2">
          <div>
            <h3 class="text-sm font-bold m-0">Taxa de Letalidade por UF (Top 14)</h3>
            <p class="text-xs text-[var(--muted-foreground)] m-0">Alagoas (AL) destacada · Linha tracejada = 7,05%</p>
          </div>
          <canvas id="canvasExpUF" height="245" class="w-full"></canvas>
        </div>

        <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-2">
          <div>
            <h3 class="text-sm font-bold m-0">Volume vs. Letalidade por Hora (0h–23h)</h3>
            <p class="text-xs text-[var(--muted-foreground)] m-0">Barras = volume de ocorrências · Linha = letalidade (%)</p>
          </div>
          <canvas id="canvasExpHora" height="245" class="w-full"></canvas>
        </div>

        <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-2">
          <div>
            <h3 class="text-sm font-bold m-0">Tipos de Acidente no Recorte</h3>
            <p class="text-xs text-[var(--muted-foreground)] m-0">Taxa de letalidade (%) e total de mortes por modalidade</p>
          </div>
          <canvas id="canvasExpTipo" height="245" class="w-full"></canvas>
        </div>

        <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-2">
          <div class="flex items-center justify-between gap-2">
            <div>
              <h3 id="titleExpCausaBR" class="text-sm font-bold m-0">Grupos de Causa no Recorte</h3>
              <p class="text-xs text-[var(--muted-foreground)] m-0">Alterne entre Grupos de Causa e Trechos (UF + BR)</p>
            </div>
            <div class="flex items-center gap-1">
              <button id="btnModeCausa" onclick="setExplorerBottomRightMode('causa')" class="pill-btn active px-2.5 py-1 rounded text-xs cursor-pointer">Causas</button>
              <button id="btnModeBR" onclick="setExplorerBottomRightMode('br')" class="pill-btn px-2.5 py-1 rounded text-xs cursor-pointer">Top BRs</button>
            </div>
          </div>
          <canvas id="canvasExpCausaBR" height="245" class="w-full"></canvas>
        </div>
      </div>
    </div>

    <!-- ==================== TAB 3: ENGENHARIA DE DADOS ==================== -->
    <div id="tab-engenharia" class="tab-pane hidden space-y-4">
      <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 class="text-sm font-bold m-0">Pipeline de Tratamento e Engenharia de Atributos</h2>
            <p class="text-xs text-[var(--muted-foreground)] m-0">Selecione uma etapa para inspecionar as transformações e dimensões da base</p>
          </div>
          <span class="px-2.5 py-1 rounded text-xs font-mono bg-[var(--secondary)] text-[var(--secondary-foreground)]">
            145.731 brutos → 145.342 finais (42 colunas)
          </span>
        </div>

        <div id="p1StepperContainer" class="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-2"></div>
        <div id="p1StepDetailBox" class="p-3.5 rounded bg-[var(--background)] border border-[var(--card-border)] text-xs space-y-1"></div>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div class="lg:col-span-6 p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-2">
          <h3 class="text-sm font-bold m-0">Padronização de Ausentes e Valores Impossíveis</h3>
          <p class="text-xs text-[var(--muted-foreground)] m-0">
            Idades até 2024 anos e anos de fabricação 0 convertidos para nulo (imputados apenas pós-split)
          </p>
          <canvas id="canvasP1Ausentes" height="230" class="w-full"></canvas>
        </div>

        <div class="lg:col-span-6 p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-3">
          <div>
            <h3 class="text-sm font-bold m-0">Outliers Sinalizados via IQR e Controle de Vazamento</h3>
            <p class="text-xs text-[var(--muted-foreground)] m-0">Eventos extremos reais (ex.: 82 veículos) são preservados e marcados com flags binárias</p>
          </div>

          <div class="overflow-x-auto">
            <table class="w-full text-xs border-collapse">
              <thead>
                <tr class="border-b border-[var(--border)] text-left text-[var(--muted-foreground)]">
                  <th class="py-1.5 pr-2">Variável</th>
                  <th class="py-1.5 px-2 font-mono">Q1 – Q3</th>
                  <th class="py-1.5 px-2 font-mono">Lim. Sup.</th>
                  <th class="py-1.5 px-2 font-mono">Máx.</th>
                  <th class="py-1.5 pl-2 font-mono">Outliers</th>
                </tr>
              </thead>
              <tbody id="tbodyP1Outliers" class="divide-y divide-[var(--card-border)]"></tbody>
            </table>
          </div>

          <div class="p-3 rounded bg-[var(--background)] border border-[var(--card-border)] text-xs space-y-1">
            <div class="font-semibold text-[var(--foreground)]">Prevenção de Vazamento de Dados (Data Leakage)</div>
            <p class="text-[var(--muted-foreground)] m-0">
              Remoção das 8 colunas de consequência pós-evento (<code>mortos</code>, <code>feridos_graves</code>, <code>feridos_leves</code>, <code>ilesos</code>, <code>ignorados</code>, <code>feridos</code>, <code>pessoas</code> e <code>classificacao_acidente</code>). Nenhuma transformação que aprende parâmetros foi aplicada antes da divisão temporal.
            </p>
          </div>
        </div>
      </div>
    </div>

    <!-- ==================== TAB 4: ANÁLISE ESTATÍSTICA ==================== -->
    <div id="tab-estatistica" class="tab-pane hidden space-y-4">
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div class="lg:col-span-7 p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-2.5">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 class="text-sm font-bold m-0">Risco Relativo (RR) dos 13 Fatores Avaliados</h3>
              <p class="text-xs text-[var(--muted-foreground)] m-0">30 testes com correção de Holm · Réplica consistente entre 2024 e 2025</p>
            </div>
            <div class="flex items-center gap-1">
              <button id="btnRRTotal" onclick="setRRChartMode('total')" class="pill-btn active px-2.5 py-1 rounded text-xs cursor-pointer">RR Geral (IC 95%)</button>
              <button id="btnRRAnos" onclick="setRRChartMode('anos')" class="pill-btn px-2.5 py-1 rounded text-xs cursor-pointer">2024 vs. 2025</button>
            </div>
          </div>
          <canvas id="canvasP2Forest" height="305" class="w-full"></canvas>
        </div>

        <div class="lg:col-span-5 space-y-4">
          <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-2">
            <h3 class="text-sm font-bold m-0">Estratificação Cochran-Mantel-Haenszel (CMH)</h3>
            <p class="text-xs text-[var(--muted-foreground)] m-0">
              Risco bruto vs. ajustado controlando por tipo de pista e zona (86% a 98% do efeito mantido):
            </p>
            <canvas id="canvasP2CMH" height="160" class="w-full"></canvas>
          </div>

          <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-2">
            <h3 class="text-sm font-bold m-0">Letalidade (%) por Dia da Semana e Turno</h3>
            <div id="heatmapSemanaTurno" class="overflow-x-auto pt-0.5"></div>
          </div>
        </div>
      </div>

      <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-2.5">
        <h3 class="text-sm font-bold m-0">Síntese dos Testes de Hipótese (H1–H9)</h3>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-2.5" id="gridHipotesesP2"></div>
      </div>
    </div>

    <!-- ==================== TAB 5: MODELAGEM PREDITIVA ==================== -->
    <div id="tab-modelagem" class="tab-pane hidden space-y-4">
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-3">
        <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-1">
          <div class="flex items-center justify-between text-xs">
            <span class="font-semibold uppercase text-[var(--primary)]">Cenário A · Retrospectivo</span>
            <span class="font-mono text-[var(--muted-foreground)]">34 variáveis</span>
          </div>
          <div class="text-lg font-bold font-mono">AP = 0,3774 <span class="text-xs font-normal text-[var(--muted-foreground)]">(5,35× Baseline)</span></div>
          <p class="text-xs text-[var(--muted-foreground)] m-0">
            ROC-AUC: 0,8504 · Brier: 0,0532. Inclui modalidade, causa e veículos para diagnóstico pós-atendimento.
          </p>
        </div>

        <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-1">
          <div class="flex items-center justify-between text-xs">
            <span class="font-semibold uppercase text-[var(--success)]">Cenário B · Preventivo</span>
            <span class="font-mono text-[var(--muted-foreground)]">12 variáveis</span>
          </div>
          <div class="text-lg font-bold font-mono">AP = 0,1534 <span class="text-xs font-normal text-[var(--muted-foreground)]">(2,17× Baseline)</span></div>
          <p class="text-xs text-[var(--muted-foreground)] m-0">
            ROC-AUC: 0,6859 · Brier: 0,0632. Utiliza apenas localização e calendário/horário para priorização prévia.
          </p>
        </div>

        <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-1">
          <div class="flex items-center justify-between text-xs">
            <span class="font-semibold uppercase text-[var(--muted-foreground)]">Protocolo Experimental</span>
            <span class="font-mono text-[var(--muted-foreground)]">Validação Temporal</span>
          </div>
          <div class="text-lg font-bold font-mono">Treino 2024 → Teste 2025</div>
          <p class="text-xs text-[var(--muted-foreground)] m-0">
            Seleção em 3 janelas expansivas de 2024 (73.006) e avaliação final cega em 2025 (72.336; 5.104 fatais).
          </p>
        </div>
      </div>

      <!-- Threshold Simulator -->
      <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-4">
        <div class="flex flex-wrap items-center justify-between gap-3 border-b border-[var(--card-border)] pb-3">
          <div>
            <h3 class="text-sm font-bold m-0">Simulador de Limiar de Decisão e Matriz de Confusão (Teste 2025)</h3>
            <p class="text-xs text-[var(--muted-foreground)] m-0">Explore o equilíbrio entre Precisão, Recall, F1-Score e volume de alertas</p>
          </div>
          <div class="flex items-center gap-1.5">
            <button id="btnSimModA" onclick="setP3Model('xgboost_A')" class="pill-btn active px-3 py-1 rounded text-xs cursor-pointer">XGBoost Cenário A</button>
            <button id="btnSimModB" onclick="setP3Model('xgboost_B')" class="pill-btn px-3 py-1 rounded text-xs cursor-pointer">XGBoost Cenário B</button>
          </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-12 gap-4 items-center">
          <div class="lg:col-span-5 space-y-3">
            <div class="p-3 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-2">
              <div class="flex items-center justify-between text-xs">
                <span class="font-medium">Limiar de Probabilidade:</span>
                <span id="lblP3Threshold" class="font-mono font-bold text-sm text-[var(--primary)]">0.2067 (Ótimo 2024)</span>
              </div>
              <input id="rngP3Threshold" type="range" min="0" max="45" value="9" oninput="onP3ThresholdInput()" class="w-full cursor-pointer" />
              <div class="flex items-center gap-2 pt-1">
                <button id="btnSnapOficial" onclick="snapP3Threshold('oficial')" class="pill-btn active px-2.5 py-1 rounded text-xs cursor-pointer">
                  Limiar Ótimo F1 (2024)
                </button>
                <button id="btnSnap05" onclick="snapP3Threshold('0.5')" class="pill-btn px-2.5 py-1 rounded text-xs cursor-pointer">
                  Limiar Padrão (0,50)
                </button>
              </div>
            </div>

            <div class="grid grid-cols-2 gap-2">
              <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]">
                <div class="text-xs text-[var(--muted-foreground)]">Precision</div>
                <div id="p3KpiPrecision" class="text-base font-bold font-mono tabular-nums mt-0.5">40,06%</div>
              </div>
              <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]">
                <div class="text-xs text-[var(--muted-foreground)]">Recall</div>
                <div id="p3KpiRecall" class="text-base font-bold font-mono tabular-nums mt-0.5">43,48%</div>
              </div>
              <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]">
                <div class="text-xs text-[var(--muted-foreground)]">F1-Score</div>
                <div id="p3KpiF1" class="text-base font-bold font-mono tabular-nums text-[var(--primary)] mt-0.5">41,70%</div>
              </div>
              <div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)]">
                <div class="text-xs text-[var(--muted-foreground)]">Alertas Gerados</div>
                <div id="p3KpiAlertas" class="text-base font-bold font-mono tabular-nums mt-0.5">5.539 (7,7%)</div>
              </div>
            </div>

            <div class="grid grid-cols-2 gap-2 text-xs font-mono">
              <div class="p-2 rounded bg-[var(--success)]/15 border border-[var(--success)]/30">
                <div class="text-[var(--muted-foreground)] font-sans">Verdadeiro Positivo (TP)</div>
                <div id="cmTP" class="text-sm font-bold text-[var(--success)]">2.219</div>
              </div>
              <div class="p-2 rounded bg-[var(--warning)]/15 border border-[var(--warning)]/30">
                <div class="text-[var(--muted-foreground)] font-sans">Falso Positivo (FP)</div>
                <div id="cmFP" class="text-sm font-bold text-[var(--warning)]">3.320</div>
              </div>
              <div class="p-2 rounded bg-[var(--error)]/15 border border-[var(--error)]/30">
                <div class="text-[var(--muted-foreground)] font-sans">Falso Negativo (FN)</div>
                <div id="cmFN" class="text-sm font-bold text-[var(--error)]">2.885</div>
              </div>
              <div class="p-2 rounded bg-[var(--secondary)] border border-[var(--border)]">
                <div class="text-[var(--muted-foreground)] font-sans">Verdadeiro Negativo (TN)</div>
                <div id="cmTN" class="text-sm font-bold">63.912</div>
              </div>
            </div>
          </div>

          <div class="lg:col-span-7 space-y-1.5">
            <div class="text-xs font-medium text-[var(--muted-foreground)]">Curvas Precision, Recall e F1 por Limiar (2025)</div>
            <canvas id="canvasP3Threshold" height="260" class="w-full"></canvas>
          </div>
        </div>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-2">
          <h3 class="text-sm font-bold m-0">Validação Temporal em 2024 (Average Precision)</h3>
          <canvas id="canvasP3Comparacao" height="220" class="w-full"></canvas>
        </div>

        <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-2">
          <h3 class="text-sm font-bold m-0">Curva de Calibração no Teste de 2025</h3>
          <canvas id="canvasP3Calibracao" height="220" class="w-full"></canvas>
        </div>
      </div>
    </div>

    <!-- ==================== TAB 6: EXPLICABILIDADE & SIMULADOR ==================== -->
    <div id="tab-explicabilidade" class="tab-pane hidden space-y-4">
      <!-- Gain Curve Simulator -->
      <div class="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-4">
        <div class="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--card-border)] pb-3">
          <div>
            <h3 class="text-sm font-bold m-0">Curva de Ganho e Priorização Operacional (2025)</h3>
            <p class="text-xs text-[var(--muted-foreground)] m-0">
              Proporção de óbitos cobertos ao focar recursos nos acidentes de maior risco previsto
            </p>
          </div>
          <div class="flex items-center gap-1.5" id="gainBtnGroup">
            <button id="gain-btn-5" onclick="setGainPct(5)" class="pill-btn px-2.5 py-1 rounded text-xs cursor-pointer">Top 5%</button>
            <button id="gain-btn-10" onclick="setGainPct(10)" class="pill-btn active px-2.5 py-1 rounded text-xs cursor-pointer">Top 10%</button>
            <button id="gain-btn-20" onclick="setGainPct(20)" class="pill-btn px-2.5 py-1 rounded text-xs cursor-pointer">Top 20%</button>
            <button id="gain-btn-30" onclick="setGainPct(30)" class="pill-btn px-2.5 py-1 rounded text-xs cursor-pointer">Top 30%</button>
          </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-12 gap-4 items-center">
          <div class="lg:col-span-5 space-y-3">
            <div class="p-3 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-2">
              <div class="flex items-center justify-between text-xs">
                <span class="font-medium">Fração Priorizada (2025):</span>
                <span id="lblGainPct" class="font-mono font-bold text-sm text-[var(--primary)]">Top 10% (7.234 acid.)</span>
              </div>
              <input id="rngGainPct" type="range" min="1" max="50" value="10" oninput="updateGainSimulator()" class="w-full cursor-pointer" />
            </div>

            <div class="space-y-2">
              <div class="p-3 rounded bg-[var(--primary)]/10 border border-[var(--primary)]/30 space-y-0.5">
                <div class="flex items-center justify-between text-xs">
                  <span class="font-semibold text-[var(--primary)]">Modelo A (Retrospectivo)</span>
                  <span id="gainLiftA" class="font-mono font-bold text-[var(--primary)]">Lift 5,07×</span>
                </div>
                <div id="gainMortesA" class="text-base font-bold font-mono">50,74% das mortes (2.590 / 5.104)</div>
                <div id="gainTaxaA" class="text-xs text-[var(--muted-foreground)]">Letalidade no recorte: 35,81%</div>
              </div>

              <div class="p-3 rounded bg-[var(--success)]/10 border border-[var(--success)]/30 space-y-0.5">
                <div class="flex items-center justify-between text-xs">
                  <span class="font-semibold text-[var(--success)]">Modelo B (Local + Hora)</span>
                  <span id="gainLiftB" class="font-mono font-bold text-[var(--success)]">Lift 2,63×</span>
                </div>
                <div id="gainMortesB" class="text-base font-bold font-mono">26,31% das mortes (1.343 / 5.104)</div>
                <div id="gainTaxaB" class="text-xs text-[var(--muted-foreground)]">Letalidade no recorte: 18,57%</div>
              </div>
            </div>
          </div>

          <div class="lg:col-span-7">
            <canvas id="canvasP4Gain" height="240" class="w-full"></canvas>
          </div>
        </div>
      </div>

      <!-- SHAP Global & EDA Alignment -->
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div class="lg:col-span-7 p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-2.5">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 class="text-sm font-bold m-0">Importância Global TreeSHAP por Variável</h3>
              <p class="text-xs text-[var(--muted-foreground)] m-0">Média do |SHAP| em log-odds (amostra de 10.000 acidentes de 2025)</p>
            </div>
            <div class="flex items-center gap-1">
              <button id="btnShapA" onclick="setShapScenario('A')" class="pill-btn active px-2.5 py-1 rounded text-xs cursor-pointer">Cenário A</button>
              <button id="btnShapB" onclick="setShapScenario('B')" class="pill-btn px-2.5 py-1 rounded text-xs cursor-pointer">Cenário B</button>
            </div>
          </div>
          <canvas id="canvasP4ShapImp" height="245" class="w-full"></canvas>
          <div id="shapFamiliesStrip" class="grid grid-cols-2 sm:grid-cols-4 gap-2 pt-1"></div>
        </div>

        <div class="lg:col-span-5 p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-2.5">
          <div>
            <h3 class="text-sm font-bold m-0">Multiplicador de Odds SHAP (Cenário A)</h3>
            <p class="text-xs text-[var(--muted-foreground)] m-0">Razão de chances condicional (<code>exp(Δ log-odds)</code>)</p>
          </div>
          <canvas id="canvasP4Sinais" height="245" class="w-full"></canvas>
        </div>
      </div>

      <!-- Real Case Study & Risk Calculator -->
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div class="lg:col-span-6 p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-2.5">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 class="text-sm font-bold m-0">Explicação Local: Acidente Real (MA · BR-135 · km 314 · 04h)</h3>
              <p class="text-xs text-[var(--muted-foreground)] m-0">Contribuições em log-odds para a probabilidade prevista</p>
            </div>
            <div class="flex items-center gap-1">
              <button id="btnCasoA" onclick="setCasoScenario('A')" class="pill-btn active px-2.5 py-1 rounded text-xs cursor-pointer">Modelo A (90%)</button>
              <button id="btnCasoB" onclick="setCasoScenario('B')" class="pill-btn px-2.5 py-1 rounded text-xs cursor-pointer">Modelo B (42%)</button>
            </div>
          </div>
          <canvas id="canvasP4Caso" height="225" class="w-full"></canvas>
        </div>

        <div class="lg:col-span-6 p-4 rounded-lg bg-[var(--card)] border border-[var(--border)] space-y-3">
          <div>
            <h3 class="text-sm font-bold m-0">Simulador de Risco Combinado (Log-Odds SHAP)</h3>
            <p class="text-xs text-[var(--muted-foreground)] m-0">Selecione os fatores presentes na ocorrência para simular a severidade</p>
          </div>

          <div class="grid grid-cols-2 sm:grid-cols-3 gap-2 text-xs">
            <label class="check-pill p-2 rounded flex items-center gap-2 cursor-pointer">
              <input type="checkbox" id="chkCalcFrontal" checked onchange="updateRiskCalculator()" class="accent-[var(--primary)]" />
              <span>Colisão Frontal</span>
            </label>
            <label class="check-pill p-2 rounded flex items-center gap-2 cursor-pointer">
              <input type="checkbox" id="chkCalcCaminhao" checked onchange="updateRiskCalculator()" class="accent-[var(--primary)]" />
              <span>Caminhão</span>
            </label>
            <label class="check-pill p-2 rounded flex items-center gap-2 cursor-pointer">
              <input type="checkbox" id="chkCalcPedestre" onchange="updateRiskCalculator()" class="accent-[var(--primary)]" />
              <span>Pedestre</span>
            </label>
            <label class="check-pill p-2 rounded flex items-center gap-2 cursor-pointer">
              <input type="checkbox" id="chkCalcSimples" checked onchange="updateRiskCalculator()" class="accent-[var(--primary)]" />
              <span>Pista Simples</span>
            </label>
            <label class="check-pill p-2 rounded flex items-center gap-2 cursor-pointer">
              <input type="checkbox" id="chkCalcRural" checked onchange="updateRiskCalculator()" class="accent-[var(--primary)]" />
              <span>Trecho Rural</span>
            </label>
            <label class="check-pill p-2 rounded flex items-center gap-2 cursor-pointer">
              <input type="checkbox" id="chkCalcNoite" checked onchange="updateRiskCalculator()" class="accent-[var(--primary)]" />
              <span>Noite / Madrugada</span>
            </label>
            <label class="check-pill p-2 rounded flex items-center gap-2 cursor-pointer">
              <input type="checkbox" id="chkCalcNNE" checked onchange="updateRiskCalculator()" class="accent-[var(--primary)]" />
              <span>Norte / Nordeste</span>
            </label>
            <label class="check-pill p-2 rounded flex items-center gap-2 cursor-pointer">
              <input type="checkbox" id="chkCalcMoto" onchange="updateRiskCalculator()" class="accent-[var(--primary)]" />
              <span>Motocicleta</span>
            </label>
            <label class="check-pill p-2 rounded flex items-center gap-2 cursor-pointer">
              <input type="checkbox" id="chkCalcChuva" onchange="updateRiskCalculator()" class="accent-[var(--primary)]" />
              <span>Chuva / Neblina</span>
            </label>
          </div>

          <div class="p-3.5 rounded-lg bg-[var(--background)] border border-[var(--card-border)] space-y-2">
            <div class="flex items-center justify-between">
              <div>
                <div class="text-xs text-[var(--muted-foreground)]">Probabilidade Estimada de Fatalidade</div>
                <div id="calcProbOut" class="text-2xl font-bold font-mono text-[var(--error)]">74,2%</div>
              </div>
              <div class="text-right">
                <div class="text-xs text-[var(--muted-foreground)]">Multiplicador de Odds</div>
                <div id="calcOddsOut" class="text-lg font-bold font-mono text-[var(--primary)]">38,0×</div>
              </div>
            </div>
            <div class="w-full h-2 rounded-full bg-[var(--secondary)] overflow-hidden">
              <div id="calcRiskBar" class="h-full bg-[var(--error)] transition-all duration-200" style="width: 74%"></div>
            </div>
            <div id="calcEmpiricalNote" class="text-xs text-[var(--muted-foreground)]"></div>
          </div>
        </div>
      </div>
    </div>

  </main>

  <footer class="max-w-7xl mx-auto px-5 py-5 border-t border-[var(--border)] mt-6 text-xs text-[var(--muted-foreground)] flex flex-wrap items-center justify-between gap-2">
    <div>Ciência de Dados · UFAL · Instituto de Computação</div>
    <div class="font-mono">Dados Abertos PRF (2024–2025) · N = 145.342</div>
  </footer>

  <script>
    const DADOS = __DADOS_JSON_PLACEHOLDER__;

    function ensureThemeVariables() {
      const rootStyle = getComputedStyle(document.documentElement);
      const hasHostTheme = rootStyle.getPropertyValue('--background').trim() !== '';
      if (!hasHostTheme) {
        document.getElementById('btnThemeToggle').classList.remove('hidden');
        applyStandalonePalette(window.standaloneLightMode || false);
      }
    }

    function applyStandalonePalette(isLight) {
      const s = document.documentElement.style;
      if (isLight) {
        document.documentElement.classList.add('light');
        s.setProperty('--background', '#f8fafc');
        s.setProperty('--content', '#ffffff');
        s.setProperty('--card', '#ffffff');
        s.setProperty('--sidebar', '#f1f5f9');
        s.setProperty('--card-border', '#e2e8f0');
        s.setProperty('--border', '#cbd5e1');
        s.setProperty('--foreground', '#0f172a');
        s.setProperty('--muted-foreground', '#475569');
        s.setProperty('--placeholder', '#94a3b8');
        s.setProperty('--primary', '#2563eb');
        s.setProperty('--primary-foreground', '#ffffff');
        s.setProperty('--secondary', '#e2e8f0');
        s.setProperty('--secondary-foreground', '#1e293b');
        s.setProperty('--accent', '#3b82f6');
        s.setProperty('--success', '#16a34a');
        s.setProperty('--warning', '#d97706');
        s.setProperty('--error', '#dc2626');
        s.setProperty('--chart-1', '#2563eb');
        s.setProperty('--chart-2', '#dc2626');
        s.setProperty('--chart-3', '#d97706');
        s.setProperty('--chart-4', '#16a34a');
        s.setProperty('--chart-5', '#7c3aed');
      } else {
        document.documentElement.classList.remove('light');
        s.setProperty('--background', '#0b0f19');
        s.setProperty('--content', '#111827');
        s.setProperty('--card', '#131c2e');
        s.setProperty('--sidebar', '#0f172a');
        s.setProperty('--card-border', '#1e293b');
        s.setProperty('--border', '#26334d');
        s.setProperty('--foreground', '#f1f5f9');
        s.setProperty('--muted-foreground', '#94a3b8');
        s.setProperty('--placeholder', '#64748b');
        s.setProperty('--primary', '#3b82f6');
        s.setProperty('--primary-foreground', '#ffffff');
        s.setProperty('--secondary', '#1e293b');
        s.setProperty('--secondary-foreground', '#e2e8f0');
        s.setProperty('--accent', '#60a5fa');
        s.setProperty('--success', '#22c55e');
        s.setProperty('--warning', '#f59e0b');
        s.setProperty('--error', '#ef4444');
        s.setProperty('--chart-1', '#60a5fa');
        s.setProperty('--chart-2', '#f87171');
        s.setProperty('--chart-3', '#fbbf24');
        s.setProperty('--chart-4', '#4ade80');
        s.setProperty('--chart-5', '#a78bfa');
      }
    }

    function toggleStandaloneTheme() {
      window.standaloneLightMode = !window.standaloneLightMode;
      applyStandalonePalette(window.standaloneLightMode);
      redrawAllCanvases();
    }

    function getThemeColors() {
      const cs = getComputedStyle(document.documentElement);
      const isLight = document.documentElement.classList.contains('light');
      return {
        isLight,
        fg: cs.getPropertyValue('--foreground').trim() || (isLight ? '#0f172a' : '#f1f5f9'),
        muted: cs.getPropertyValue('--muted-foreground').trim() || (isLight ? '#475569' : '#94a3b8'),
        border: cs.getPropertyValue('--border').trim() || (isLight ? '#cbd5e1' : '#26334d'),
        card: cs.getPropertyValue('--card').trim() || (isLight ? '#ffffff' : '#131c2e'),
        primary: cs.getPropertyValue('--primary').trim() || '#3b82f6',
        error: cs.getPropertyValue('--error').trim() || '#ef4444',
        warning: cs.getPropertyValue('--warning').trim() || '#f59e0b',
        success: cs.getPropertyValue('--success').trim() || '#22c55e',
        c5: cs.getPropertyValue('--chart-5').trim() || '#a78bfa',
      };
    }

    // State
    let currentTab = 'visao';
    let explorerBottomRightMode = 'causa';
    let selectedP1Step = 0;
    let p2RRMode = 'total';
    let p3Model = 'xgboost_A';
    let p3ThresholdIdx = 9;
    let shapScenario = 'A';
    let casoScenario = 'A';

    function switchTab(tabId) {
      currentTab = tabId;
      const tabs = ['visao', 'explorador', 'engenharia', 'estatistica', 'modelagem', 'explicabilidade'];
      tabs.forEach(t => {
        const pane = document.getElementById('tab-' + t);
        const btn = document.getElementById('tab-btn-' + t);
        if (t === tabId) {
          pane.classList.remove('hidden');
          btn.classList.add('active');
          btn.classList.remove('text-[var(--muted-foreground)]');
        } else {
          pane.classList.add('hidden');
          btn.classList.remove('active');
          btn.classList.add('text-[var(--muted-foreground)]');
        }
      });
      requestAnimationFrame(() => redrawAllCanvases());
    }

    function fmtInt(n) {
      return Math.round(n).toLocaleString('pt-BR');
    }
    function fmtPct(n, dec = 2) {
      return Number(n).toFixed(dec).replace('.', ',') + '%';
    }

    function wilsonCI(sucessos, n) {
      if (n <= 0) return [0, 0];
      const z = 1.96;
      const p = sucessos / n;
      const denom = 1 + (z * z) / n;
      const center = (p + (z * z) / (2 * n)) / denom;
      const half = (z * Math.sqrt((p * (1 - p)) / n + (z * z) / (4 * n * n))) / denom;
      return [Math.max(0, (center - half) * 100), Math.min(100, (center + half) * 100)];
    }

    function setupCanvas(canvasId, heightPx) {
      const canvas = document.getElementById(canvasId);
      if (!canvas) return null;
      const rect = canvas.getBoundingClientRect();
      const width = Math.max(rect.width || 560, 280);
      const height = heightPx || Number(canvas.getAttribute('height')) || 250;
      const dpr = window.devicePixelRatio || 1;
      canvas.width = width * dpr;
      canvas.height = height * dpr;
      canvas.style.height = height + 'px';
      const ctx = canvas.getContext('2d');
      ctx.scale(dpr, dpr);
      ctx.clearRect(0, 0, width, height);
      return { ctx, width, height };
    }

    // ==================== TAB 1: VISÃO EXECUTIVA ====================
    function drawVisaoSegmentosChart() {
      const setup = setupCanvas('canvasVisaoSegmentos', 260);
      if (!setup) return;
      const { ctx, width, height } = setup;
      const tc = getThemeColors();

      const segs = DADOS.p4_explicabilidade.segmentos_insights;
      const padL = 220, padR = 58, padT = 18, padB = 24;
      const plotW = Math.max(60, width - padL - padR);
      const plotH = height - padT - padB;
      const maxVal = 40;

      ctx.strokeStyle = tc.border;
      ctx.lineWidth = 0.6;
      ctx.font = '11px sans-serif';
      ctx.fillStyle = tc.muted;
      [0, 10, 20, 30, 40].forEach(v => {
        const x = padL + (v / maxVal) * plotW;
        ctx.beginPath();
        ctx.moveTo(x, padT - 4);
        ctx.lineTo(x, height - padB);
        ctx.stroke();
        ctx.textAlign = 'center';
        ctx.fillText(v + '%', x, height - 6);
      });

      const xBase = padL + (7.05 / maxVal) * plotW;
      ctx.strokeStyle = tc.error;
      ctx.setLineDash([4, 3]);
      ctx.lineWidth = 1.3;
      ctx.beginPath();
      ctx.moveTo(xBase, padT - 6);
      ctx.lineTo(xBase, height - padB);
      ctx.stroke();
      ctx.setLineDash([]);

      const rowH = plotH / segs.length;
      segs.forEach((s, i) => {
        const yCenter = padT + i * rowH + rowH * 0.5;
        const barH = Math.min(13, rowH * 0.6);
        const val24 = s.taxa_2024 * 100;
        const val25 = s.taxa_2025 * 100;
        const valTotal = s.taxa_fatal * 100;

        ctx.fillStyle = tc.fg;
        ctx.textAlign = 'right';
        ctx.font = '11px sans-serif';
        const label = s.descricao.replace('Pista simples + noite/madrugada + Norte/Nordeste', 'Simples + Noite + N/NE');
        ctx.fillText(label, padL - 8, yCenter + 3.5);

        const isMyth = ['moto', 'chuva_neblina', 'feriado'].includes(s.segmento);
        ctx.fillStyle = isMyth ? tc.muted : (valTotal >= 25 ? tc.error : tc.primary);
        const wTotal = (valTotal / maxVal) * plotW;
        ctx.fillRect(padL, yCenter - barH / 2, wTotal, barH);

        const x24 = padL + (val24 / maxVal) * plotW;
        const x25 = padL + (val25 / maxVal) * plotW;
        ctx.fillStyle = tc.warning;
        ctx.beginPath(); ctx.arc(x24, yCenter, 2.8, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = tc.success;
        ctx.beginPath(); ctx.arc(x25, yCenter, 2.8, 0, Math.PI * 2); ctx.fill();

        ctx.fillStyle = tc.fg;
        ctx.textAlign = 'left';
        ctx.font = 'bold 10.5px monospace';
        ctx.fillText(fmtPct(valTotal, 1), padL + Math.max(wTotal, x24, x25) + 6, yCenter + 3.5);
      });
    }

    // ==================== TAB 2: EXPLORADOR MULTIDIMENSIONAL ====================
    function highlightPresetButton(activePreset) {
      const presets = ['reset', 'alvo_prioritario', 'pista_simples', 'nordeste', 'pedestre_noturno', 'caminhao_rural'];
      presets.forEach(p => {
        const btn = document.getElementById('preset-' + p);
        if (btn) btn.classList.toggle('active', p === activePreset);
      });
    }

    function applyPresetFilter(preset) {
      switchTab('explorador');
      document.getElementById('fltAno').value = 'all';
      document.getElementById('fltRegiao').value = 'all';
      document.getElementById('fltPista').value = 'all';
      document.getElementById('fltNoturno').value = 'all';
      document.getElementById('fltRural').value = 'all';
      document.getElementById('fltEnvolvido').value = 'all';

      if (preset === 'alvo_prioritario') {
        document.getElementById('fltRegiao').value = 'Norte_Nordeste';
        document.getElementById('fltPista').value = 'Simples';
        document.getElementById('fltNoturno').value = '1';
      } else if (preset === 'pista_simples') {
        document.getElementById('fltPista').value = 'Simples';
      } else if (preset === 'nordeste') {
        document.getElementById('fltRegiao').value = 'Nordeste';
      } else if (preset === 'pedestre_noturno') {
        document.getElementById('fltNoturno').value = '1';
        document.getElementById('fltEnvolvido').value = 'pedestre';
      } else if (preset === 'caminhao_rural') {
        document.getElementById('fltRural').value = '1';
        document.getElementById('fltEnvolvido').value = 'caminhao';
      }
      highlightPresetButton(preset);
      updateExplorer();
    }

    function onManualFilterChange() {
      const fAno = document.getElementById('fltAno').value;
      const fReg = document.getElementById('fltRegiao').value;
      const fPista = document.getElementById('fltPista').value;
      const fNot = document.getElementById('fltNoturno').value;
      const fRur = document.getElementById('fltRural').value;
      const fEnv = document.getElementById('fltEnvolvido').value;

      let matched = null;
      if (fAno === 'all' && fReg === 'all' && fPista === 'all' && fNot === 'all' && fRur === 'all' && fEnv === 'all') {
        matched = 'reset';
      } else if (fAno === 'all' && fReg === 'Norte_Nordeste' && fPista === 'Simples' && fNot === '1' && fRur === 'all' && fEnv === 'all') {
        matched = 'alvo_prioritario';
      } else if (fAno === 'all' && fReg === 'all' && fPista === 'Simples' && fNot === 'all' && fRur === 'all' && fEnv === 'all') {
        matched = 'pista_simples';
      } else if (fAno === 'all' && fReg === 'Nordeste' && fPista === 'all' && fNot === 'all' && fRur === 'all' && fEnv === 'all') {
        matched = 'nordeste';
      } else if (fAno === 'all' && fReg === 'all' && fPista === 'all' && fNot === '1' && fRur === 'all' && fEnv === 'pedestre') {
        matched = 'pedestre_noturno';
      } else if (fAno === 'all' && fReg === 'all' && fPista === 'all' && fNot === 'all' && fRur === '1' && fEnv === 'caminhao') {
        matched = 'caminhao_rural';
      }
      highlightPresetButton(matched);
      updateExplorer();
    }

    function setExplorerBottomRightMode(mode) {
      explorerBottomRightMode = mode;
      document.getElementById('btnModeCausa').classList.toggle('active', mode === 'causa');
      document.getElementById('btnModeBR').classList.toggle('active', mode === 'br');
      document.getElementById('titleExpCausaBR').textContent =
        mode === 'causa' ? 'Grupos de Causa no Recorte' : 'Top Trechos Federais (UF + BR)';
      updateExplorer();
    }

    function matchRegiao(regVal, fltRegiao) {
      if (fltRegiao === 'all') return true;
      if (fltRegiao === 'Norte_Nordeste') return regVal === 'Norte' || regVal === 'Nordeste';
      return regVal === fltRegiao;
    }

    function updateExplorer() {
      const fAno = document.getElementById('fltAno').value;
      const fReg = document.getElementById('fltRegiao').value;
      const fPista = document.getElementById('fltPista').value;
      const fNot = document.getElementById('fltNoturno').value;
      const fRur = document.getElementById('fltRural').value;
      const fEnv = document.getElementById('fltEnvolvido').value;

      const cg = DADOS.explorador.cubo_geral;
      let totalN = 0, totalFat = 0;
      for (const r of cg.rows) {
        if (fAno !== 'all' && String(r[0]) !== fAno) continue;
        if (!matchRegiao(r[1], fReg)) continue;
        if (fPista !== 'all' && r[2] !== fPista) continue;
        if (fNot !== 'all' && String(r[3]) !== fNot) continue;
        if (fRur !== 'all' && String(r[4]) !== fRur) continue;
        if (fEnv === 'pedestre' && r[5] !== 1) continue;
        if (fEnv === 'caminhao' && r[6] !== 1) continue;
        if (fEnv === 'moto' && r[7] !== 1) continue;
        totalN += r[8];
        totalFat += r[9];
      }

      const baseN = DADOS.meta.total_tratado;
      const baseFat = DADOS.meta.total_fatais;
      const baseTaxa = baseFat / baseN;
      const sliceTaxa = totalN > 0 ? (totalFat / totalN) : 0;
      const [icLo, icHi] = wilsonCI(totalFat, totalN);
      const rr = totalN > 0 ? (sliceTaxa / baseTaxa) : 0;

      document.getElementById('expKpiAcidentes').textContent = fmtInt(totalN);
      document.getElementById('expKpiAcidentesPct').textContent = fmtPct((totalN / baseN) * 100, 1) + ' do total nacional';
      document.getElementById('expKpiFatais').textContent = fmtInt(totalFat);
      document.getElementById('expKpiFataisPct').textContent = fmtPct((totalFat / baseFat) * 100, 1) + ' das mortes';
      document.getElementById('expKpiTaxa').textContent = fmtPct(sliceTaxa * 100, 2);
      document.getElementById('expKpiIC').textContent = `IC 95%: ${fmtPct(icLo, 2)} – ${fmtPct(icHi, 2)}`;
      document.getElementById('expKpiRR').textContent = rr.toFixed(2).replace('.', ',') + '×';

      if (currentTab === 'explorador') {
        drawExplorerUF(fAno, fReg, fPista, fNot, fRur);
        drawExplorerHora(fAno, fReg, fPista, fRur);
        drawExplorerTipo(fAno, fReg, fPista, fNot, fRur);
        drawExplorerCausaBR(fAno, fReg, fPista, fNot, fRur);
      }
    }

    function drawExplorerUF(fAno, fReg, fPista, fNot, fRur) {
      const setup = setupCanvas('canvasExpUF', 245);
      if (!setup) return;
      const { ctx, width, height } = setup;
      const tc = getThemeColors();

      const mapUF = {};
      for (const r of DADOS.explorador.cubo_uf.rows) {
        if (fAno !== 'all' && String(r[0]) !== fAno) continue;
        if (!matchRegiao(r[1], fReg)) continue;
        if (fPista !== 'all' && r[3] !== fPista) continue;
        if (fNot !== 'all' && String(r[4]) !== fNot) continue;
        if (fRur !== 'all' && String(r[5]) !== fRur) continue;
        const uf = r[2];
        if (!mapUF[uf]) mapUF[uf] = { n: 0, fat: 0 };
        mapUF[uf].n += r[6];
        mapUF[uf].fat += r[7];
      }

      const items = Object.entries(mapUF)
        .filter(([, v]) => v.n >= 30)
        .map(([uf, v]) => ({ uf, n: v.n, fat: v.fat, taxa: (v.fat / v.n) * 100 }))
        .sort((a, b) => b.taxa - a.taxa)
        .slice(0, 14);

      if (items.length === 0) {
        ctx.fillStyle = tc.muted;
        ctx.fillText('Sem dados suficientes neste filtro.', 20, 40);
        return;
      }

      const padL = 38, padR = 60, padT = 10, padB = 20;
      const plotW = Math.max(50, width - padL - padR);
      const plotH = height - padT - padB;
      const maxTaxa = Math.max(22, ...items.map(d => d.taxa));
      const rowH = plotH / items.length;

      const xBase = padL + (7.05 / maxTaxa) * plotW;
      ctx.strokeStyle = tc.error;
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ctx.moveTo(xBase, padT);
      ctx.lineTo(xBase, height - padB);
      ctx.stroke();
      ctx.setLineDash([]);

      items.forEach((d, i) => {
        const y = padT + i * rowH + rowH * 0.5;
        const barH = Math.min(13, rowH * 0.68);
        const w = (d.taxa / maxTaxa) * plotW;

        ctx.fillStyle = tc.fg;
        ctx.font = d.uf === 'AL' ? 'bold 11px monospace' : '11px monospace';
        ctx.textAlign = 'right';
        ctx.fillText(d.uf, padL - 6, y + 3.5);

        ctx.fillStyle = d.uf === 'AL' ? tc.warning : (d.taxa >= 12 ? tc.error : tc.primary);
        ctx.fillRect(padL, y - barH / 2, w, barH);

        ctx.fillStyle = tc.fg;
        ctx.textAlign = 'left';
        ctx.font = '10.5px monospace';
        ctx.fillText(`${fmtPct(d.taxa, 1)} (${d.fat})`, padL + w + 5, y + 3.5);
      });
    }

    function drawExplorerHora(fAno, fReg, fPista, fRur) {
      const setup = setupCanvas('canvasExpHora', 245);
      if (!setup) return;
      const { ctx, width, height } = setup;
      const tc = getThemeColors();

      const horas = Array.from({ length: 24 }, (_, h) => ({ hora: h, n: 0, fat: 0 }));
      for (const r of DADOS.explorador.cubo_hora.rows) {
        if (fAno !== 'all' && String(r[0]) !== fAno) continue;
        if (!matchRegiao(r[1], fReg)) continue;
        if (fPista !== 'all' && r[2] !== fPista) continue;
        if (fRur !== 'all' && String(r[3]) !== fRur) continue;
        const h = Number(r[4]);
        if (h >= 0 && h < 24) {
          horas[h].n += r[5];
          horas[h].fat += r[6];
        }
      }

      horas.forEach(d => { d.taxa = d.n > 0 ? (d.fat / d.n) * 100 : 0; });
      const maxN = Math.max(1, ...horas.map(d => d.n));
      const maxTaxa = Math.max(15, ...horas.map(d => d.taxa)) * 1.1;

      const padL = 36, padR = 38, padT = 14, padB = 24;
      const plotW = Math.max(60, width - padL - padR);
      const plotH = height - padT - padB;
      const stepX = plotW / 24;

      horas.forEach((d, i) => {
        const x = padL + i * stepX;
        const barW = Math.max(4, stepX * 0.66);
        const barH = (d.n / maxN) * plotH;
        const isNight = d.hora <= 5 || d.hora >= 18;
        ctx.fillStyle = isNight ? (tc.isLight ? 'rgba(59,130,246,0.28)' : 'rgba(96,165,250,0.25)') : (tc.isLight ? 'rgba(148,163,184,0.32)' : 'rgba(148,163,184,0.18)');
        ctx.fillRect(x + (stepX - barW) / 2, padT + plotH - barH, barW, barH);

        if (i % 2 === 0) {
          ctx.fillStyle = tc.muted;
          ctx.font = '10px monospace';
          ctx.textAlign = 'center';
          ctx.fillText(d.hora + 'h', x + stepX / 2, height - 6);
        }
      });

      ctx.strokeStyle = tc.error;
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      horas.forEach((d, i) => {
        const cx = padL + i * stepX + stepX / 2;
        const cy = padT + plotH - (d.taxa / maxTaxa) * plotH;
        if (i === 0) ctx.moveTo(cx, cy);
        else ctx.lineTo(cx, cy);
      });
      ctx.stroke();

      horas.forEach((d, i) => {
        const cx = padL + i * stepX + stepX / 2;
        const cy = padT + plotH - (d.taxa / maxTaxa) * plotH;
        ctx.fillStyle = tc.error;
        ctx.beginPath();
        ctx.arc(cx, cy, 2.6, 0, Math.PI * 2);
        ctx.fill();
      });

      ctx.fillStyle = tc.error;
      ctx.font = '10px monospace';
      ctx.textAlign = 'left';
      [0, Math.round(maxTaxa / 2), Math.round(maxTaxa)].forEach(v => {
        const y = padT + plotH - (v / maxTaxa) * plotH;
        ctx.fillText(v + '%', width - padR + 4, y + 3);
      });
    }

    function drawExplorerTipo(fAno, fReg, fPista, fNot, fRur) {
      const setup = setupCanvas('canvasExpTipo', 245);
      if (!setup) return;
      const { ctx, width, height } = setup;
      const tc = getThemeColors();

      const mapT = {};
      for (const r of DADOS.explorador.cubo_tipo.rows) {
        if (fAno !== 'all' && String(r[0]) !== fAno) continue;
        if (!matchRegiao(r[1], fReg)) continue;
        if (fPista !== 'all' && r[2] !== fPista) continue;
        if (fNot !== 'all' && String(r[3]) !== fNot) continue;
        if (fRur !== 'all' && String(r[4]) !== fRur) continue;
        const t = r[5];
        if (!mapT[t]) mapT[t] = { n: 0, fat: 0 };
        mapT[t].n += r[6];
        mapT[t].fat += r[7];
      }

      const items = Object.entries(mapT)
        .filter(([, v]) => v.n >= 20)
        .map(([tipo, v]) => ({ tipo, n: v.n, fat: v.fat, taxa: (v.fat / v.n) * 100 }))
        .sort((a, b) => b.fat - a.fat)
        .slice(0, 9);

      const padL = 175, padR = 68, padT = 10, padB = 18;
      const plotW = Math.max(50, width - padL - padR);
      const plotH = height - padT - padB;
      const maxTaxa = Math.max(35, ...items.map(d => d.taxa));
      const rowH = plotH / Math.max(1, items.length);

      items.forEach((d, i) => {
        const y = padT + i * rowH + rowH * 0.5;
        const barH = Math.min(13, rowH * 0.65);
        const w = (d.taxa / maxTaxa) * plotW;

        ctx.fillStyle = tc.fg;
        ctx.font = '11px sans-serif';
        ctx.textAlign = 'right';
        const shortName = d.tipo.length > 26 ? d.tipo.slice(0, 25) + '…' : d.tipo;
        ctx.fillText(shortName, padL - 8, y + 3.5);

        ctx.fillStyle = d.taxa >= 20 ? tc.error : tc.primary;
        ctx.fillRect(padL, y - barH / 2, w, barH);

        ctx.fillStyle = tc.fg;
        ctx.font = '10.5px monospace';
        ctx.textAlign = 'left';
        ctx.fillText(`${fmtPct(d.taxa, 1)} (${d.fat})`, padL + w + 5, y + 3.5);
      });
    }

    function drawExplorerCausaBR(fAno, fReg, fPista, fNot, fRur) {
      const setup = setupCanvas('canvasExpCausaBR', 245);
      if (!setup) return;
      const { ctx, width, height } = setup;
      const tc = getThemeColors();

      if (explorerBottomRightMode === 'br') {
        const items = DADOS.explorador.top_uf_br
          .filter(d => matchRegiao(d.regiao, fReg))
          .slice(0, 10);

        const padL = 95, padR = 72, padT = 10, padB = 18;
        const plotW = Math.max(50, width - padL - padR);
        const plotH = height - padT - padB;
        const maxTaxa = Math.max(25, ...items.map(d => d.taxa_pct));
        const rowH = plotH / Math.max(1, items.length);

        items.forEach((d, i) => {
          const y = padT + i * rowH + rowH * 0.5;
          const barH = Math.min(13, rowH * 0.65);
          const w = (d.taxa_pct / maxTaxa) * plotW;

          ctx.fillStyle = tc.fg;
          ctx.font = 'bold 11px monospace';
          ctx.textAlign = 'right';
          ctx.fillText(`${d.uf} · ${d.br}`, padL - 8, y + 3.5);

          ctx.fillStyle = d.uf === 'AL' ? tc.warning : tc.error;
          ctx.fillRect(padL, y - barH / 2, w, barH);

          ctx.fillStyle = tc.fg;
          ctx.font = '10.5px monospace';
          ctx.textAlign = 'left';
          ctx.fillText(`${fmtPct(d.taxa_pct, 1)} (${d.fatais}/${d.n})`, padL + w + 5, y + 3.5);
        });
        return;
      }

      const mapC = {};
      for (const r of DADOS.explorador.cubo_causa.rows) {
        if (fAno !== 'all' && String(r[0]) !== fAno) continue;
        if (!matchRegiao(r[1], fReg)) continue;
        if (fPista !== 'all' && r[2] !== fPista) continue;
        if (fNot !== 'all' && String(r[3]) !== fNot) continue;
        if (fRur !== 'all' && String(r[4]) !== fRur) continue;
        const c = r[5];
        if (!mapC[c]) mapC[c] = { n: 0, fat: 0 };
        mapC[c].n += r[6];
        mapC[c].fat += r[7];
      }

      const items = Object.entries(mapC)
        .map(([causa, v]) => ({ causa: causa.replaceAll('_', ' '), n: v.n, fat: v.fat, taxa: v.n > 0 ? (v.fat / v.n) * 100 : 0 }))
        .sort((a, b) => b.taxa - a.taxa);

      const padL = 175, padR = 68, padT = 10, padB = 18;
      const plotW = Math.max(50, width - padL - padR);
      const plotH = height - padT - padB;
      const maxTaxa = Math.max(35, ...items.map(d => d.taxa));
      const rowH = plotH / Math.max(1, items.length);

      items.forEach((d, i) => {
        const y = padT + i * rowH + rowH * 0.5;
        const barH = Math.min(13, rowH * 0.65);
        const w = (d.taxa / maxTaxa) * plotW;

        ctx.fillStyle = tc.fg;
        ctx.font = '11px sans-serif';
        ctx.textAlign = 'right';
        ctx.fillText(d.causa, padL - 8, y + 3.5);

        ctx.fillStyle = d.taxa >= 15 ? tc.error : tc.c5;
        ctx.fillRect(padL, y - barH / 2, w, barH);

        ctx.fillStyle = tc.fg;
        ctx.font = '10.5px monospace';
        ctx.textAlign = 'left';
        ctx.fillText(`${fmtPct(d.taxa, 1)} (${d.fat})`, padL + w + 5, y + 3.5);
      });
    }

    // ==================== TAB 3: ENGENHARIA DE DADOS ====================
    const P1_STEP_NOTES = [
      'Base bruta de ocorrências (2024–2025): 145.731 registros em 30 colunas.',
      'Integração com os 391.077 registros de pessoas/veículos resumidos por acidente (+8 colunas; 0 perdas).',
      'Padronização de rótulos ausentes ("Ignorado", "Não Informado", "NA") para "Nao_informado" em 2.291 células.',
      'Remoção de 389 ocorrências de suicídio presumido e sinistro pessoal (99,73% retidos).',
      'Anulação de 20.841 idades impossíveis (até 2024 anos) e 35.155 anos de fabricação inválidos (0/1900).',
      'Criação do alvo binário, faixa horária, feriados nacionais, região IBGE, 9 grupos de causa e 8 flags de traçado.',
      'Detecção de outliers via regra IQR com criação de 4 colunas binárias (*_outlier) sem truncar valores reais.',
      'Remoção de 8 variáveis pós-evento (consequências que vazariam o alvo) e atributos redundantes: 42 colunas finais.'
    ];

    function initP1Tab() {
      const etapas = DADOS.p1_engenharia.etapas_pipeline;
      const container = document.getElementById('p1StepperContainer');
      container.innerHTML = etapas.map((e, i) => `
        <button onclick="selectP1Step(${i})" id="p1-step-btn-${i}" class="step-card p-2.5 rounded text-left cursor-pointer ${i === selectedP1Step ? 'active' : ''}">
          <div class="text-xs font-mono text-[var(--muted-foreground)]">0${i + 1}</div>
          <div class="text-xs font-bold mt-0.5 truncate">${e.etapa}</div>
          <div class="text-xs font-mono text-[var(--primary)] mt-1">${fmtInt(e.linhas)} × ${e.colunas}c</div>
        </button>
      `).join('');
      selectP1Step(selectedP1Step);

      const tbOut = document.getElementById('tbodyP1Outliers');
      tbOut.innerHTML = DADOS.p1_engenharia.outliers.map(o => `
        <tr>
          <td class="py-1.5 pr-2 font-mono font-semibold">${o.variavel}</td>
          <td class="py-1.5 px-2 font-mono">${o.q1} – ${o.q3}</td>
          <td class="py-1.5 px-2 font-mono">${o.limite_superior}</td>
          <td class="py-1.5 px-2 font-mono text-[var(--warning)] font-bold">${o.maximo}</td>
          <td class="py-1.5 pl-2 font-mono">${fmtPct(o.pct_outliers, 2)} (${fmtInt(o.n_outliers)})</td>
        </tr>
      `).join('');
    }

    function selectP1Step(idx) {
      selectedP1Step = idx;
      const etapas = DADOS.p1_engenharia.etapas_pipeline;
      etapas.forEach((_, i) => {
        const btn = document.getElementById('p1-step-btn-' + i);
        if (btn) btn.classList.toggle('active', i === idx);
      });
      const e = etapas[idx];
      document.getElementById('p1StepDetailBox').innerHTML = `
        <div class="flex flex-wrap items-center justify-between gap-2">
          <span class="font-bold text-xs text-[var(--foreground)]">0${idx + 1} · ${e.etapa}</span>
          <span class="font-mono text-xs text-[var(--primary)] font-semibold">
            ${fmtInt(e.linhas)} linhas × ${e.colunas} colunas
          </span>
        </div>
        <p class="text-[var(--muted-foreground)] m-0">${P1_STEP_NOTES[idx] || ''}</p>
      `;
    }

    function drawP1AusentesChart() {
      const setup = setupCanvas('canvasP1Ausentes', 230);
      if (!setup) return;
      const { ctx, width, height } = setup;
      const tc = getThemeColors();

      const items = DADOS.p1_engenharia.ausentes_antes_depois.slice(0, 7);
      const padL = 195, padR = 65, padT = 12, padB = 20;
      const plotW = Math.max(50, width - padL - padR);
      const plotH = height - padT - padB;
      const maxPct = 16;
      const rowH = plotH / items.length;

      items.forEach((d, i) => {
        const y = padT + i * rowH + rowH * 0.5;
        const barH = Math.min(13, rowH * 0.65);
        const w = (d.pct_antes / maxPct) * plotW;

        ctx.fillStyle = tc.fg;
        ctx.font = '11px sans-serif';
        ctx.textAlign = 'right';
        ctx.fillText(`${d.coluna} (${d.origem})`, padL - 8, y + 3.5);

        ctx.fillStyle = d.coluna.includes('impossível') ? tc.error : tc.primary;
        ctx.fillRect(padL, y - barH / 2, w, barH);

        ctx.fillStyle = tc.fg;
        ctx.font = '10.5px monospace';
        ctx.textAlign = 'left';
        ctx.fillText(`${fmtPct(d.pct_antes, 2)} (${fmtInt(d.n_antes)})`, padL + w + 5, y + 3.5);
      });
    }

    // ==================== TAB 4: ANÁLISE ESTATÍSTICA ====================
    function setRRChartMode(mode) {
      p2RRMode = mode;
      document.getElementById('btnRRTotal').classList.toggle('active', mode === 'total');
      document.getElementById('btnRRAnos').classList.toggle('active', mode === 'anos');
      drawP2ForestChart();
    }

    function drawP2ForestChart() {
      const setup = setupCanvas('canvasP2Forest', 305);
      if (!setup) return;
      const { ctx, width, height } = setup;
      const tc = getThemeColors();

      const items = [...DADOS.p2_eda.fatores_risco].sort((a, b) => b.rr - a.rr);
      const padL = 210, padR = 65, padT = 16, padB = 24;
      const plotW = Math.max(60, width - padL - padR);
      const plotH = height - padT - padB;
      const maxRR = 5.0;
      const rowH = plotH / items.length;

      ctx.strokeStyle = tc.border;
      ctx.lineWidth = 0.6;
      ctx.font = '10.5px monospace';
      ctx.fillStyle = tc.muted;
      [0, 1, 2, 3, 4, 5].forEach(v => {
        const x = padL + (v / maxRR) * plotW;
        ctx.beginPath();
        ctx.moveTo(x, padT - 4);
        ctx.lineTo(x, height - padB);
        ctx.stroke();
        ctx.textAlign = 'center';
        ctx.fillText(v + '×', x, height - 6);
      });

      const xOne = padL + (1.0 / maxRR) * plotW;
      ctx.strokeStyle = tc.fg;
      ctx.setLineDash([4, 3]);
      ctx.lineWidth = 1.1;
      ctx.beginPath();
      ctx.moveTo(xOne, padT - 6);
      ctx.lineTo(xOne, height - padB);
      ctx.stroke();
      ctx.setLineDash([]);

      items.forEach((d, i) => {
        const y = padT + i * rowH + rowH * 0.5;
        ctx.fillStyle = tc.fg;
        ctx.font = '11px sans-serif';
        ctx.textAlign = 'right';
        const shortLabel = d.fator.replace(' (vs. dupla/múltipla)', '').replace(' (vs. tempo seco)', '');
        ctx.fillText(shortLabel, padL - 8, y + 3.5);

        if (p2RRMode === 'total') {
          const xLo = padL + (d.rr_ic_inf / maxRR) * plotW;
          const xHi = padL + (d.rr_ic_sup / maxRR) * plotW;
          const xMid = padL + (d.rr / maxRR) * plotW;

          ctx.strokeStyle = d.rr > 1.15 ? tc.error : (d.rr < 0.95 ? tc.success : tc.muted);
          ctx.lineWidth = 2.2;
          ctx.beginPath();
          ctx.moveTo(xLo, y);
          ctx.lineTo(xHi, y);
          ctx.stroke();

          ctx.fillStyle = ctx.strokeStyle;
          ctx.beginPath();
          ctx.arc(xMid, y, 3.8, 0, Math.PI * 2);
          ctx.fill();

          ctx.fillStyle = tc.fg;
          ctx.font = 'bold 10.5px monospace';
          ctx.textAlign = 'left';
          ctx.fillText(`${d.rr.toFixed(2).replace('.', ',')}×`, xHi + 6, y + 3.5);
        } else {
          const x24 = padL + (d.rr_2024 / maxRR) * plotW;
          const x25 = padL + (d.rr_2025 / maxRR) * plotW;
          ctx.fillStyle = tc.primary;
          ctx.fillRect(padL, y - 5, x24 - padL, 4.5);
          ctx.fillStyle = tc.warning;
          ctx.fillRect(padL, y + 0.5, x25 - padL, 4.5);

          ctx.fillStyle = tc.fg;
          ctx.font = '10px monospace';
          ctx.textAlign = 'left';
          ctx.fillText(`${d.rr_2024.toFixed(2)} / ${d.rr_2025.toFixed(2)}`, Math.max(x24, x25) + 5, y + 3.5);
        }
      });
    }

    function drawP2CMHChart() {
      const setup = setupCanvas('canvasP2CMH', 160);
      if (!setup) return;
      const { ctx, width, height } = setup;
      const tc = getThemeColors();

      const items = DADOS.p2_eda.estratificadas_resumo;
      const padL = 180, padR = 60, padT = 10, padB = 20;
      const plotW = Math.max(50, width - padL - padR);
      const plotH = height - padT - padB;
      const maxRR = 2.5;
      const rowH = plotH / items.length;

      items.forEach((d, i) => {
        const y = padT + i * rowH + rowH * 0.5;
        ctx.fillStyle = tc.fg;
        ctx.font = '10.5px sans-serif';
        ctx.textAlign = 'right';
        const lbl = d.analise.replace('Noite/madrugada, controlando ', 'Noite | ').replace('Pista simples, controlando ', 'Simples | ').replace('Norte/Nordeste, controlando ', 'N/NE | ');
        ctx.fillText(lbl, padL - 8, y + 3.5);

        const wBruto = (d.rr_bruto / maxRR) * plotW;
        const wMH = (d.rr_ajustado_mh / maxRR) * plotW;

        ctx.fillStyle = tc.muted;
        ctx.fillRect(padL, y - 5.5, wBruto, 4.5);
        ctx.fillStyle = tc.primary;
        ctx.fillRect(padL, y + 1, wMH, 4.5);

        ctx.fillStyle = tc.fg;
        ctx.font = 'bold 10px monospace';
        ctx.textAlign = 'left';
        ctx.fillText(`${d.rr_ajustado_mh.toFixed(2)}× (${Math.round(d.pct_efeito_mantido)}%)`, padL + Math.max(wBruto, wMH) + 5, y + 3.5);
      });
    }

    function initP2Tab() {
      const dias = ['segunda-feira', 'terça-feira', 'quarta-feira', 'quinta-feira', 'sexta-feira', 'sábado', 'domingo'];
      const faixas = ['Madrugada', 'Manha', 'Tarde', 'Noite'];
      const mapSF = {};
      DADOS.p2_eda.semana_x_faixa_horaria.forEach(r => {
        mapSF[r.dia_semana + '__' + r.faixa_horaria] = r;
      });

      let html = `<table class="w-full text-xs border-collapse text-center font-mono">
        <thead>
          <tr class="text-[var(--muted-foreground)] font-sans">
            <th class="py-1 text-left">Dia</th>
            ${faixas.map(f => `<th class="py-1 px-1">${f}</th>`).join('')}
          </tr>
        </thead>
        <tbody class="divide-y divide-[var(--card-border)]">`;

      dias.forEach(d => {
        html += `<tr><td class="py-1 pr-2 text-left font-sans font-medium capitalize">${d.replace('-feira', '')}</td>`;
        faixas.forEach(f => {
          const cell = mapSF[d + '__' + f];
          const t = cell ? cell.taxa_pct : 0;
          const bg = t >= 11 ? 'bg-[var(--error)]/30 text-[var(--foreground)] font-bold'
                   : t >= 8 ? 'bg-[var(--warning)]/25 text-[var(--foreground)] font-semibold'
                   : 'bg-[var(--secondary)]/50 text-[var(--muted-foreground)]';
          html += `<td class="p-0.5"><div class="py-1 rounded ${bg}">${fmtPct(t, 1)}</div></td>`;
        });
        html += `</tr>`;
      });
      html += `</tbody></table>`;
      document.getElementById('heatmapSemanaTurno').innerHTML = html;

      const gridH = document.getElementById('gridHipotesesP2');
      gridH.innerHTML = DADOS.p2_eda.veredito_hipoteses.map(h => {
        const isConf = h.veredito === 'confirmada';
        const isRej = h.veredito.includes('rejeitada');
        const badgeCls = isConf
          ? 'bg-[var(--success)]/15 text-[var(--success)]'
          : (isRej ? 'bg-[var(--error)]/15 text-[var(--error)]' : 'bg-[var(--warning)]/15 text-[var(--warning)]');
        return `
          <div class="p-3 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1">
            <div class="flex items-center justify-between gap-2">
              <span class="font-mono font-bold text-xs text-[var(--primary)]">${h.hipotese}</span>
              <span class="px-2 py-0.5 rounded text-xs font-semibold ${badgeCls}">${h.veredito}</span>
            </div>
            <div class="text-xs font-medium text-[var(--foreground)]">${h.enunciado}</div>
          </div>
        `;
      }).join('');
    }

    // ==================== TAB 5: MODELAGEM PREDITIVA ====================
    function setP3Model(mod) {
      p3Model = mod;
      document.getElementById('btnSimModA').classList.toggle('active', mod === 'xgboost_A');
      document.getElementById('btnSimModB').classList.toggle('active', mod === 'xgboost_B');
      snapP3Threshold('oficial');
    }

    function snapP3Threshold(type) {
      const arr = DADOS.p3_modelagem.limiares_2025[p3Model];
      const rng = document.getElementById('rngP3Threshold');
      rng.max = arr.length - 1;
      let idx = 0;
      if (type === 'oficial') {
        idx = arr.findIndex(d => d.oficial);
        if (idx < 0) idx = 5;
      } else {
        idx = arr.findIndex(d => Math.abs(d.limiar - 0.5) < 0.005);
        if (idx < 0) idx = Math.floor(arr.length / 2);
      }
      p3ThresholdIdx = idx;
      rng.value = idx;
      renderP3ThresholdState();
    }

    function onP3ThresholdInput() {
      p3ThresholdIdx = Number(document.getElementById('rngP3Threshold').value);
      renderP3ThresholdState();
    }

    function renderP3ThresholdState() {
      const arr = DADOS.p3_modelagem.limiares_2025[p3Model];
      const pt = arr[p3ThresholdIdx] || arr[0];
      const isStd05 = Math.abs(pt.limiar - 0.5) < 0.005;

      document.getElementById('btnSnapOficial').classList.toggle('active', Boolean(pt.oficial));
      document.getElementById('btnSnap05').classList.toggle('active', isStd05);

      document.getElementById('lblP3Threshold').textContent =
        pt.limiar.toFixed(4) + (pt.oficial ? ' (Ótimo 2024)' : (isStd05 ? ' (Padrão 0,50)' : ''));
      document.getElementById('p3KpiPrecision').textContent = fmtPct(pt.precision, 2);
      document.getElementById('p3KpiRecall').textContent = fmtPct(pt.recall, 2);
      document.getElementById('p3KpiF1').textContent = fmtPct(pt.f1, 2);
      document.getElementById('p3KpiAlertas').textContent = `${fmtInt(pt.alertas)} (${fmtPct(pt.pct_alertas, 1)})`;

      document.getElementById('cmTP').textContent = fmtInt(pt.tp);
      document.getElementById('cmFP').textContent = fmtInt(pt.fp);
      document.getElementById('cmFN').textContent = fmtInt(pt.fn);
      document.getElementById('cmTN').textContent = fmtInt(pt.tn);

      if (currentTab === 'modelagem') {
        drawP3ThresholdCurve();
      }
    }

    function drawP3ThresholdCurve() {
      const setup = setupCanvas('canvasP3Threshold', 260);
      if (!setup) return;
      const { ctx, width, height } = setup;
      const tc = getThemeColors();

      const arr = DADOS.p3_modelagem.limiares_2025[p3Model];
      const padL = 42, padR = 20, padT = 20, padB = 26;
      const plotW = Math.max(60, width - padL - padR);
      const plotH = height - padT - padB;
      const maxX = 0.90;

      ctx.strokeStyle = tc.border;
      ctx.lineWidth = 0.6;
      ctx.font = '10px monospace';
      ctx.fillStyle = tc.muted;
      [0, 25, 50, 75, 100].forEach(v => {
        const y = padT + plotH - (v / 100) * plotH;
        ctx.beginPath();
        ctx.moveTo(padL, y);
        ctx.lineTo(width - padR, y);
        ctx.stroke();
        ctx.textAlign = 'right';
        ctx.fillText(v + '%', padL - 5, y + 3);
      });

      [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9].forEach(v => {
        const x = padL + (v / maxX) * plotW;
        ctx.textAlign = 'center';
        ctx.fillText(v.toFixed(1), x, height - 6);
      });

      function plotSeries(key, color, lw = 2.0) {
        ctx.strokeStyle = color;
        ctx.lineWidth = lw;
        ctx.beginPath();
        arr.forEach((d, i) => {
          const x = padL + (d.limiar / maxX) * plotW;
          const y = padT + plotH - (d[key] / 100) * plotH;
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        });
        ctx.stroke();
      }

      plotSeries('precision', tc.warning, 2.0);
      plotSeries('recall', tc.success, 2.0);
      plotSeries('f1', tc.primary, 2.5);

      const pt = arr[p3ThresholdIdx] || arr[0];
      const xCur = padL + (pt.limiar / maxX) * plotW;
      ctx.strokeStyle = tc.error;
      ctx.setLineDash([4, 3]);
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(xCur, padT);
      ctx.lineTo(xCur, height - padB);
      ctx.stroke();
      ctx.setLineDash([]);

      ctx.font = 'bold 11px sans-serif';
      ctx.textAlign = 'left';
      ctx.fillStyle = tc.primary; ctx.fillText('F1-Score', padL + 8, padT + 12);
      ctx.fillStyle = tc.warning; ctx.fillText('Precision', padL + 78, padT + 12);
      ctx.fillStyle = tc.success; ctx.fillText('Recall', padL + 150, padT + 12);
    }

    function drawP3ComparacaoChart() {
      const setup = setupCanvas('canvasP3Comparacao', 220);
      if (!setup) return;
      const { ctx, width, height } = setup;
      const tc = getThemeColors();

      const rows = DADOS.p3_modelagem.resumo_validacao_2024;
      const padL = 175, padR = 55, padT = 10, padB = 18;
      const plotW = Math.max(50, width - padL - padR);
      const plotH = height - padT - padB;
      const maxAP = 0.42;
      const rowH = plotH / rows.length;

      rows.forEach((r, i) => {
        const y = padT + i * rowH + rowH * 0.5;
        const barH = Math.min(11, rowH * 0.68);
        const w = (r.ap_media / maxAP) * plotW;

        ctx.fillStyle = tc.fg;
        ctx.font = '10px monospace';
        ctx.textAlign = 'right';
        const name = `${r.cenario} · ${r.algoritmo.replace('regressao_logistica', 'logistica')} (${r.variante.slice(0, 4)})`;
        ctx.fillText(name, padL - 6, y + 3);

        const isWinner = r.algoritmo === 'xgboost' && r.variante === 'padrao';
        ctx.fillStyle = isWinner ? tc.primary : (r.cenario === 'A' ? tc.c5 : tc.muted);
        ctx.fillRect(padL, y - barH / 2, w, barH);

        ctx.fillStyle = tc.fg;
        ctx.textAlign = 'left';
        ctx.fillText(r.ap_media.toFixed(3), padL + w + 5, y + 3);
      });
    }

    function drawP3CalibracaoChart() {
      const setup = setupCanvas('canvasP3Calibracao', 220);
      if (!setup) return;
      const { ctx, width, height } = setup;
      const tc = getThemeColors();

      const padL = 42, padR = 20, padT = 16, padB = 24;
      const plotW = Math.max(60, width - padL - padR);
      const plotH = height - padT - padB;

      ctx.strokeStyle = tc.muted;
      ctx.setLineDash([4, 4]);
      ctx.beginPath();
      ctx.moveTo(padL, padT + plotH);
      ctx.lineTo(padL + plotW, padT);
      ctx.stroke();
      ctx.setLineDash([]);

      const cal = DADOS.p3_modelagem.calibracao_2025;
      ['xgboost_A', 'xgboost_B'].forEach((mod, idx) => {
        const pts = cal.filter(d => d.modelo === mod);
        ctx.strokeStyle = idx === 0 ? tc.primary : tc.success;
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        pts.forEach((p, i) => {
          const x = padL + p.probabilidade_media * plotW;
          const y = padT + plotH - p.fracao_fatal * plotH;
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        });
        ctx.stroke();

        pts.forEach(p => {
          const x = padL + p.probabilidade_media * plotW;
          const y = padT + plotH - p.fracao_fatal * plotH;
          ctx.fillStyle = idx === 0 ? tc.primary : tc.success;
          ctx.beginPath();
          ctx.arc(x, y, 3.2, 0, Math.PI * 2);
          ctx.fill();
        });
      });

      ctx.font = 'bold 11px sans-serif';
      ctx.textAlign = 'left';
      ctx.fillStyle = tc.primary; ctx.fillText('XGBoost A (Brier 0,053)', padL + 10, padT + 14);
      ctx.fillStyle = tc.success; ctx.fillText('XGBoost B (Brier 0,063)', padL + 10, padT + 28);
    }

    // ==================== TAB 6: EXPLICABILIDADE & SIMULADOR ====================
    function setGainPct(pct) {
      document.getElementById('rngGainPct').value = pct;
      updateGainSimulator();
    }

    function updateGainSimulator() {
      const pct = Number(document.getElementById('rngGainPct').value);
      [5, 10, 20, 30].forEach(p => {
        const btn = document.getElementById('gain-btn-' + p);
        if (btn) btn.classList.toggle('active', p === pct);
      });

      const ptA = DADOS.p3_modelagem.ganho_2025.xgboost_A[pct - 1];
      const ptB = DADOS.p3_modelagem.ganho_2025.xgboost_B[pct - 1];

      document.getElementById('lblGainPct').textContent = `Top ${pct}% (${fmtInt(ptA.n_acidentes)} acid.)`;
      document.getElementById('gainLiftA').textContent = `Lift ${ptA.lift.toFixed(2).replace('.', ',')}×`;
      document.getElementById('gainMortesA').textContent = `${fmtPct(ptA.pct_mortes, 2)} das mortes (${fmtInt(ptA.mortes_cobertas)} / 5.104)`;
      document.getElementById('gainTaxaA').textContent = `Letalidade no recorte: ${fmtPct(ptA.taxa_fatal_pct, 2)}`;

      document.getElementById('gainLiftB').textContent = `Lift ${ptB.lift.toFixed(2).replace('.', ',')}×`;
      document.getElementById('gainMortesB').textContent = `${fmtPct(ptB.pct_mortes, 2)} das mortes (${fmtInt(ptB.mortes_cobertas)} / 5.104)`;
      document.getElementById('gainTaxaB').textContent = `Letalidade no recorte: ${fmtPct(ptB.taxa_fatal_pct, 2)}`;

      if (currentTab === 'explicabilidade') {
        drawP4GainChart();
      }
    }

    function drawP4GainChart() {
      const setup = setupCanvas('canvasP4Gain', 240);
      if (!setup) return;
      const { ctx, width, height } = setup;
      const tc = getThemeColors();

      const padL = 42, padR = 20, padT = 16, padB = 24;
      const plotW = Math.max(60, width - padL - padR);
      const plotH = height - padT - padB;

      ctx.strokeStyle = tc.border;
      ctx.lineWidth = 0.6;
      ctx.font = '10px monospace';
      ctx.fillStyle = tc.muted;
      [0, 25, 50, 75, 100].forEach(v => {
        const y = padT + plotH - (v / 100) * plotH;
        ctx.beginPath();
        ctx.moveTo(padL, y);
        ctx.lineTo(width - padR, y);
        ctx.stroke();
        ctx.textAlign = 'right';
        ctx.fillText(v + '%', padL - 5, y + 3);

        const x = padL + (v / 100) * plotW;
        ctx.textAlign = 'center';
        ctx.fillText(v + '%', x, height - 6);
      });

      ctx.strokeStyle = tc.muted;
      ctx.setLineDash([4, 4]);
      ctx.beginPath();
      ctx.moveTo(padL, padT + plotH);
      ctx.lineTo(padL + plotW, padT);
      ctx.stroke();
      ctx.setLineDash([]);

      ['xgboost_A', 'xgboost_B'].forEach((mod, idx) => {
        const pts = DADOS.p3_modelagem.ganho_2025[mod];
        ctx.strokeStyle = idx === 0 ? tc.primary : tc.success;
        ctx.lineWidth = 2.4;
        ctx.beginPath();
        ctx.moveTo(padL, padT + plotH);
        pts.forEach(p => {
          const x = padL + (p.pct_acidentes / 100) * plotW;
          const y = padT + plotH - (p.pct_mortes / 100) * plotH;
          ctx.lineTo(x, y);
        });
        ctx.stroke();
      });

      const pct = Number(document.getElementById('rngGainPct').value);
      const xSel = padL + (pct / 100) * plotW;
      ctx.strokeStyle = tc.error;
      ctx.setLineDash([3, 3]);
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(xSel, padT);
      ctx.lineTo(xSel, height - padB);
      ctx.stroke();
      ctx.setLineDash([]);

      const ptA = DADOS.p3_modelagem.ganho_2025.xgboost_A[pct - 1];
      const ptB = DADOS.p3_modelagem.ganho_2025.xgboost_B[pct - 1];
      const yA = padT + plotH - (ptA.pct_mortes / 100) * plotH;
      const yB = padT + plotH - (ptB.pct_mortes / 100) * plotH;

      ctx.fillStyle = tc.primary;
      ctx.beginPath(); ctx.arc(xSel, yA, 4.2, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = tc.success;
      ctx.beginPath(); ctx.arc(xSel, yB, 4.2, 0, Math.PI * 2); ctx.fill();
    }

    function setShapScenario(scen) {
      shapScenario = scen;
      document.getElementById('btnShapA').classList.toggle('active', scen === 'A');
      document.getElementById('btnShapB').classList.toggle('active', scen === 'B');
      drawP4ShapImpChart();
    }

    function drawP4ShapImpChart() {
      const setup = setupCanvas('canvasP4ShapImp', 245);
      if (!setup) return;
      const { ctx, width, height } = setup;
      const tc = getThemeColors();

      const imp = (shapScenario === 'A' ? DADOS.p4_explicabilidade.shap_importancia_A : DADOS.p4_explicabilidade.shap_importancia_B).slice(0, 12);
      const fams = shapScenario === 'A' ? DADOS.p4_explicabilidade.shap_familias_A : DADOS.p4_explicabilidade.shap_familias_B;

      document.getElementById('shapFamiliesStrip').innerHTML = fams.slice(0, 4).map(f => `
        <div class="p-2 rounded bg-[var(--background)] border border-[var(--card-border)] text-xs">
          <div class="text-[var(--muted-foreground)] truncate">${f.familia}</div>
          <div class="font-mono font-bold text-sm text-[var(--primary)]">${fmtPct(f.pct_do_total * 100, 1)}</div>
        </div>
      `).join('');

      const padL = 160, padR = 70, padT = 8, padB = 18;
      const plotW = Math.max(50, width - padL - padR);
      const plotH = height - padT - padB;
      const maxVal = Math.max(0.32, ...imp.map(d => d.shap_medio_abs));
      const rowH = plotH / imp.length;

      imp.forEach((d, i) => {
        const y = padT + i * rowH + rowH * 0.5;
        const barH = Math.min(13, rowH * 0.68);
        const w = (d.shap_medio_abs / maxVal) * plotW;

        ctx.fillStyle = tc.fg;
        ctx.font = '11px monospace';
        ctx.textAlign = 'right';
        ctx.fillText(d.variavel, padL - 8, y + 3.5);

        ctx.fillStyle = shapScenario === 'A' ? tc.primary : tc.success;
        ctx.fillRect(padL, y - barH / 2, w, barH);

        ctx.fillStyle = tc.fg;
        ctx.font = '10.5px monospace';
        ctx.textAlign = 'left';
        ctx.fillText(`${d.shap_medio_abs.toFixed(3)} (${fmtPct(d.pct_do_total * 100, 1)})`, padL + w + 5, y + 3.5);
      });
    }

    function drawP4SinaisChart() {
      const setup = setupCanvas('canvasP4Sinais', 245);
      if (!setup) return;
      const { ctx, width, height } = setup;
      const tc = getThemeColors();

      const sinais = [...DADOS.p4_explicabilidade.shap_sinais_A].sort((a, b) => b.multiplicador_odds - a.multiplicador_odds);
      const padL = 155, padR = 55, padT = 10, padB = 20;
      const plotW = Math.max(50, width - padL - padR);
      const plotH = height - padT - padB;
      const maxOdds = 5.8;
      const rowH = plotH / sinais.length;

      const xOne = padL + (1.0 / maxOdds) * plotW;
      ctx.strokeStyle = tc.muted;
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ctx.moveTo(xOne, padT);
      ctx.lineTo(xOne, height - padB);
      ctx.stroke();
      ctx.setLineDash([]);

      sinais.forEach((s, i) => {
        const y = padT + i * rowH + rowH * 0.5;
        const barH = Math.min(13, rowH * 0.65);
        const w = (s.multiplicador_odds / maxOdds) * plotW;

        ctx.fillStyle = tc.fg;
        ctx.font = '10.5px sans-serif';
        ctx.textAlign = 'right';
        ctx.fillText(s.sinal, padL - 8, y + 3.5);

        ctx.fillStyle = !s.confirma ? tc.warning : (s.multiplicador_odds > 1 ? tc.error : tc.success);
        ctx.fillRect(padL, y - barH / 2, w, barH);

        ctx.fillStyle = tc.fg;
        ctx.font = 'bold 10px monospace';
        ctx.textAlign = 'left';
        ctx.fillText(`${s.multiplicador_odds.toFixed(2)}×`, padL + w + 5, y + 3.5);
      });
    }

    function setCasoScenario(scen) {
      casoScenario = scen;
      document.getElementById('btnCasoA').classList.toggle('active', scen === 'A');
      document.getElementById('btnCasoB').classList.toggle('active', scen === 'B');
      drawP4CasoChart();
    }

    function drawP4CasoChart() {
      const setup = setupCanvas('canvasP4Caso', 225);
      if (!setup) return;
      const { ctx, width, height } = setup;
      const tc = getThemeColors();

      const caso = DADOS.p4_explicabilidade.caso_real_2025;
      const items = casoScenario === 'A' ? caso.contribuicoes_A : caso.contribuicoes_B;
      const padL = 205, padR = 55, padT = 10, padB = 18;
      const plotW = Math.max(50, width - padL - padR);
      const plotH = height - padT - padB;
      const maxVal = casoScenario === 'A' ? 1.65 : 0.80;
      const rowH = plotH / items.length;

      items.forEach((d, i) => {
        const y = padT + i * rowH + rowH * 0.5;
        const barH = Math.min(13, rowH * 0.65);
        const w = (d.shap_logodds / maxVal) * plotW;

        ctx.fillStyle = tc.fg;
        ctx.font = '10.5px monospace';
        ctx.textAlign = 'right';
        ctx.fillText(d.fator, padL - 8, y + 3.5);

        ctx.fillStyle = tc.error;
        ctx.fillRect(padL, y - barH / 2, w, barH);

        ctx.fillStyle = tc.fg;
        ctx.font = 'bold 10px monospace';
        ctx.textAlign = 'left';
        ctx.fillText('+' + d.shap_logodds.toFixed(2), padL + w + 5, y + 3.5);
      });
    }

    function updateRiskCalculator() {
      let logOdds = -2.579;
      let deltaSum = 0;

      const frontal = document.getElementById('chkCalcFrontal').checked;
      const caminhao = document.getElementById('chkCalcCaminhao').checked;
      const pedestre = document.getElementById('chkCalcPedestre').checked;
      const simples = document.getElementById('chkCalcSimples').checked;
      const rural = document.getElementById('chkCalcRural').checked;
      const noite = document.getElementById('chkCalcNoite').checked;
      const nne = document.getElementById('chkCalcNNE').checked;
      const moto = document.getElementById('chkCalcMoto').checked;
      const chuva = document.getElementById('chkCalcChuva').checked;

      if (frontal) deltaSum += 1.400; else deltaSum -= 0.15;
      if (caminhao) deltaSum += 0.444; else deltaSum -= 0.12;
      if (pedestre) deltaSum += 0.850;
      if (simples) deltaSum += 0.249; else deltaSum -= 0.14;
      if (rural) deltaSum += 0.320; else deltaSum -= 0.22;
      if (noite) deltaSum += 0.350; else deltaSum -= 0.18;
      if (nne) deltaSum += 0.340; else deltaSum -= 0.12;
      if (moto) deltaSum += 0.282;
      if (chuva) deltaSum -= 0.108;

      const finalLogOdds = logOdds + deltaSum;
      const prob = 1 / (1 + Math.exp(-finalLogOdds));
      const probPct = prob * 100;
      const oddsMult = Math.exp(deltaSum);

      document.getElementById('calcProbOut').textContent = fmtPct(probPct, 1);
      document.getElementById('calcOddsOut').textContent = oddsMult.toFixed(1).replace('.', ',') + '×';
      document.getElementById('calcRiskBar').style.width = Math.min(100, Math.max(3, probPct)) + '%';

      let note = 'Referência na base (145.342 ocorrências): taxa média nacional = 7,05%.';
      if (frontal && simples) {
        note = 'Referência empírica: Colisão frontal em pista simples apresenta 31,4% de letalidade (2.668 óbitos).';
      } else if (pedestre && rural) {
        note = 'Referência empírica: Atropelamento de pedestre em trecho rural apresenta 36,7% de letalidade.';
      } else if (simples && noite && nne) {
        note = 'Referência empírica: Pista simples à noite no Norte/Nordeste apresenta 19,3% de letalidade (RR 3,16×).';
      }
      document.getElementById('calcEmpiricalNote').textContent = note;
    }

    function redrawAllCanvases() {
      if (currentTab === 'visao') {
        drawVisaoSegmentosChart();
      } else if (currentTab === 'explorador') {
        updateExplorer();
      } else if (currentTab === 'engenharia') {
        drawP1AusentesChart();
      } else if (currentTab === 'estatistica') {
        drawP2ForestChart();
        drawP2CMHChart();
      } else if (currentTab === 'modelagem') {
        drawP3ThresholdCurve();
        drawP3ComparacaoChart();
        drawP3CalibracaoChart();
      } else if (currentTab === 'explicabilidade') {
        drawP4GainChart();
        drawP4ShapImpChart();
        drawP4SinaisChart();
        drawP4CasoChart();
      }
    }

    window.addEventListener('resize', () => redrawAllCanvases());
    window.addEventListener('themechange', () => redrawAllCanvases());

    window.addEventListener('DOMContentLoaded', () => {
      ensureThemeVariables();
      initP1Tab();
      initP2Tab();
      snapP3Threshold('oficial');
      updateGainSimulator();
      updateRiskCalculator();
      updateExplorer();
      const params = new URLSearchParams(window.location.search);
      const hashTab = window.location.hash ? window.location.hash.replace('#', '') : '';
      const initialTab = params.get('tab') || hashTab;
      const validTabs = ['visao', 'explorador', 'engenharia', 'estatistica', 'modelagem', 'explicabilidade'];
      if (initialTab && validTabs.includes(initialTab)) {
        const preset = params.get('preset');
        switchTab(initialTab);
        if (initialTab === 'explorador' && preset) {
          applyPresetFilter(preset);
        }
      } else {
        redrawAllCanvases();
      }
    });
  </script>
</body>
</html>
"""


def gerar_html_dashboard(
    caminho_saida: Path = SAIDA_HTML_PADRAO,
    caminho_json: Path = SAIDA_JSON_PADRAO,
) -> Path:
    """Gera o arquivo HTML autossuficiente com os dados consolidados embutidos."""
    if not caminho_json.exists():
        salvar_dados_json(caminho_json)
    dados_texto = caminho_json.read_text(encoding="utf-8")
    html_final = TEMPLATE_HTML.replace("__DADOS_JSON_PLACEHOLDER__", dados_texto)
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    caminho_saida.write_text(html_final, encoding="utf-8")
    return caminho_saida


def executar(saida_html: Path = SAIDA_HTML_PADRAO, saida_json: Path = SAIDA_JSON_PADRAO) -> Path:
    """Recalcula os dados consolidados e gera o dashboard HTML."""
    salvar_dados_json(saida_json)
    return gerar_html_dashboard(saida_html, saida_json)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--saida", type=Path, default=SAIDA_HTML_PADRAO, help="Caminho do HTML gerado")
    ap.add_argument("--json", type=Path, default=SAIDA_JSON_PADRAO, help="Caminho do JSON consolidado")
    args = ap.parse_args()
    destino = executar(args.saida, args.json)
    print(f"Dashboard HTML interativo gerado com sucesso em: {destino}")
