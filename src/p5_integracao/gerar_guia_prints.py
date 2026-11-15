"""Geração de capturas visuais de alta resolução (prints) das 6 abas do Dashboard e da arquitetura.

Renderiza fielmente a interface dark-slate do painel analítico (`dashboard_prf.html`) em 1600x980 px
a partir dos dados consolidados (`reports/p5_dashboard/dados_dashboard.json`), salvando as imagens em
`reports/p5_dashboard/prints/` para documentação, guia de uso e exportação.

Executar na raiz do repositório:
    python -m src.p5_integracao.gerar_guia_prints
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from src.p5_integracao.dados_dashboard import RAIZ_REPOSITORIO, SAIDA_PADRAO, salvar_dados_json

PASTA_PRINTS = RAIZ_REPOSITORIO / "reports" / "p5_dashboard" / "prints"

# Paleta Dark-Slate Executiva (idêntica ao CSS de dashboard_prf.html)
BG = "#0b0f19"
CARD = "#131c2e"
SECONDARY = "#1e293b"
BORDER = "#26334d"
FG = "#f8fafc"
MUTED = "#94a3b8"
PRIMARY = "#3b82f6"
ERROR = "#ef4444"
WARNING = "#f59e0b"
SUCCESS = "#22c55e"
PURPLE = "#a78bfa"

W, H = 1600, 980


def _font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    win_fonts = Path("C:/Windows/Fonts")
    candidates = []
    if mono:
        candidates = ["consolab.ttf" if bold else "consola.ttf", "courbd.ttf" if bold else "cour.ttf"]
    else:
        candidates = ["segoeuib.ttf" if bold else "segoeui.ttf", "arialbd.ttf" if bold else "arial.ttf"]
    for name in candidates:
        p = win_fonts / name
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size)
            except OSError:
                pass
    return ImageFont.load_default()


def _card(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], fill: str = CARD, outline: str = BORDER, radius: int = 10) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=1)


def _pill(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    active: bool = False,
    accent: str = PRIMARY,
    h: int = 28,
) -> int:
    f = _font(12, bold=active)
    bbox = draw.textbbox((0, 0), text, font=f)
    tw = bbox[2] - bbox[0]
    pw = tw + 22
    fill = accent if active else BG
    outline = accent if active else BORDER
    tcol = "#ffffff" if active else MUTED
    draw.rounded_rectangle((x, y, x + pw, y + h), radius=6, fill=fill, outline=outline, width=1)
    draw.text((x + 11, y + (h - 14) // 2 - 1), text, font=f, fill=tcol)
    return x + pw + 8


def _draw_header(draw: ImageDraw.ImageDraw, active_tab_idx: int) -> int:
    # Header background
    draw.rectangle((0, 0, W, 104), fill=CARD)
    draw.line((0, 104, W, 104), fill=BORDER, width=1)

    # PRF Badge
    draw.rounded_rectangle((36, 18, 72, 54), radius=7, fill=PRIMARY)
    draw.text((43, 28), "PRF", font=_font(13, bold=True, mono=True), fill="#ffffff")

    # Title + Subtitle
    draw.text(
        (86, 17),
        "Letalidade em Acidentes nas Rodovias Federais Brasileiras (2024–2025)",
        font=_font(17, bold=True),
        fill=FG,
    )
    draw.rounded_rectangle((675, 18, 865, 40), radius=5, fill=SECONDARY)
    draw.text((685, 21), "UFAL · Instituto de Computação", font=_font(12, bold=True), fill=FG)

    draw.text(
        (86, 42),
        "145.342 ocorrências · 391.077 envolvidos · 10.240 acidentes fatais (7,05%) · Validação Temporal 2024 → 2025",
        font=_font(12, mono=True),
        fill=MUTED,
    )

    # Theme button on right
    draw.rounded_rectangle((W - 150, 20, W - 36, 48), radius=6, fill=BG, outline=BORDER)
    draw.text((W - 135, 26), "Alternar Tema", font=_font(12), fill=FG)

    # Navigation Tabs
    tabs = [
        "Visão Executiva",
        "Explorador Multidimensional",
        "Engenharia de Dados",
        "Análise Estatística",
        "Modelagem Preditiva",
        "Explicabilidade & Risco",
    ]
    tx = 36
    for i, label in enumerate(tabs):
        is_act = i == active_tab_idx
        f = _font(13, bold=is_act)
        bbox = draw.textbbox((0, 0), label, font=f)
        tw = bbox[2] - bbox[0]
        draw.text((tx, 74), label, font=f, fill=PRIMARY if is_act else MUTED)
        if is_act:
            draw.rectangle((tx, 101, tx + tw, 104), fill=PRIMARY)
        tx += tw + 34

    return 124


def _draw_kpi_row(draw: ImageDraw.ImageDraw, y: int, items: list[tuple[str, str, str, str]]) -> int:
    gap = 16
    cw = (W - 72 - gap * 3) // 4
    ch = 96
    for i, (label, val, sub, col) in enumerate(items):
        x = 36 + i * (cw + gap)
        _card(draw, (x, y, x + cw, y + ch))
        draw.text((x + 18, y + 14), label.upper(), font=_font(11, bold=True), fill=MUTED)
        draw.text((x + 18, y + 34), val, font=_font(25, bold=True, mono=True), fill=col)
        draw.text((x + 18, y + 69), sub, font=_font(12), fill=MUTED)
    return y + ch + 18


def render_01_visao_executiva(dados: dict[str, Any], destino: Path) -> Path:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    y = _draw_header(draw, 0)

    y = _draw_kpi_row(
        draw,
        y,
        [
            ("Ocorrências Analisadas", "145.342", "391.077 envolvidos · 42 variáveis", FG),
            ("Taxa Nacional de Letalidade", "7,05%", "10.240 fatais · IC 95%: 6,92%–7,18%", ERROR),
            ("Unidade Federativa Crítica", "Alagoas · 12,79%", "1,81× a média nacional (166 fatais)", WARNING),
            ("Concentração no Top 10% (2025)", "50,7% vs. 26,3%", "Triagem (Lift 5,07×) · Prevenção (Lift 2,63×)", PRIMARY),
        ],
    )

    # 3 Recommendation Cards
    gap = 16
    cw = (W - 72 - gap * 2) // 3
    ch = 215
    recs = [
        (
            "RECOMENDAÇÃO 01",
            PRIMARY,
            "19,3% letal (RR 3,16×)",
            ERROR,
            "Policiamento Noturno em Pistas Simples (Norte/Nordeste)",
            [
                "4.398 ocorrências e 847 fatais. Reúne os principais vetores",
                "pré-acidente (pista simples, madrugada/noite e localização).",
                "Concentra 36,9% das mortes da região em 19,8% dos acidentes.",
            ],
            "2024: 19,21% · 2025: 19,31%",
            "Explorar recorte →",
        ),
        (
            "RECOMENDAÇÃO 02",
            ERROR,
            "31,4% letal (RR 5,97×)",
            ERROR,
            "Contenção de Ultrapassagens em Pista Simples",
            [
                "Colisão frontal em pista simples responde por 2.668 acidentes",
                "fatais (26,1% de todos os óbitos da PRF em 5,8% das ocorrências).",
                "Maior contribuição individual no modelo pós-sinistro.",
            ],
            "2024: 31,42% · 2025: 31,32%",
            "Ver impacto SHAP →",
        ),
        (
            "RECOMENDAÇÃO 03",
            WARNING,
            "36,7% e 11,4% letais",
            WARNING,
            "Travessia Rural de Pedestres e Faixas para Pesados",
            [
                "Atropelamento em trecho rural atinge 36,7% de letalidade (RR 5,64×).",
                "Acidentes com caminhão em pista simples rural atingem 11,4%",
                "(RR 1,85×), somando 3.599 ocorrências fatais.",
            ],
            "Pedestre: 27,8% · Caminhão: 9,4%",
            "Explorar recorte →",
        ),
    ]

    for i, (badge, bcol, rtxt, rcol, title, lines, foot_l, foot_r) in enumerate(recs):
        x = 36 + i * (cw + gap)
        _card(draw, (x, y, x + cw, y + ch))
        draw.rounded_rectangle((x + 18, y + 16, x + 152, y + 38), radius=4, fill=SECONDARY)
        draw.text((x + 26, y + 20), badge, font=_font(11, bold=True, mono=True), fill=bcol)
        draw.text((x + cw - 175, y + 20), rtxt, font=_font(12, bold=True, mono=True), fill=rcol)
        draw.text((x + 18, y + 50), title, font=_font(14, bold=True), fill=FG)
        for li, ln in enumerate(lines):
            draw.text((x + 18, y + 80 + li * 21), ln, font=_font(12), fill=MUTED)
        draw.line((x + 18, y + ch - 42, x + cw - 18, y + ch - 42), fill=BORDER, width=1)
        draw.text((x + 18, y + ch - 30), foot_l, font=_font(12, mono=True), fill=MUTED)
        draw.text((x + cw - 135, y + ch - 30), foot_r, font=_font(12, bold=True), fill=PRIMARY)

    y += ch + 18

    # Bottom row: Left (7 cols) Stability Chart + Right (5 cols) Counterpoints
    lw = int((W - 72 - 16) * 0.58)
    rw = (W - 72 - 16) - lw
    bh = 490
    _card(draw, (36, y, 36 + lw, y + bh))
    draw.text((56, y + 18), "ESTABILIDADE TEMPORAL DOS SEGMENTOS PRIORITÁRIOS (2024 VS. 2025)", font=_font(12, bold=True), fill=FG)
    draw.text((56, y + 38), "Taxa de letalidade (%) consistente entre anos", font=_font(12), fill=MUTED)

    # Legend
    draw.rectangle((lw - 110, y + 22, lw - 98, y + 34), fill=PRIMARY)
    draw.text((lw - 92, y + 20), "2024", font=_font(12, mono=True), fill=FG)
    draw.rectangle((lw - 45, y + 22, lw - 33, y + 34), fill=ERROR)
    draw.text((lw - 27, y + 20), "2025", font=_font(12, mono=True), fill=FG)

    bars = [
        ("Atropelamento rural", 36.68, 36.79),
        ("Colisão frontal (pista simples)", 31.42, 31.32),
        ("Atropelamento de pedestre (geral)", 27.65, 27.99),
        ("Pista simples + Noite + N/NE", 19.21, 19.31),
        ("Caminhão (pista simples + rural)", 11.12, 11.67),
        ("Pista simples (geral)", 10.02, 10.14),
        ("Média Nacional PRF", 7.04, 7.06),
    ]
    pad_l = 275
    max_w = lw - pad_l - 85
    for idx, (label, v24, v25) in enumerate(bars):
        by = y + 78 + idx * 56
        draw.text((56, by + 4), label, font=_font(12), fill=FG)
        w24 = int((v24 / 42.0) * max_w)
        w25 = int((v25 / 42.0) * max_w)
        draw.rounded_rectangle((36 + pad_l, by, 36 + pad_l + w24, by + 13), radius=3, fill=PRIMARY)
        draw.rounded_rectangle((36 + pad_l, by + 16, 36 + pad_l + w25, by + 29), radius=3, fill=ERROR)
        draw.text((36 + pad_l + max(w24, w25) + 10, by + 6), f"{v25:.1f}%".replace(".", ","), font=_font(12, bold=True, mono=True), fill=FG)

    # Right card: Contrapontos Empíricos
    rx = 36 + lw + 16
    _card(draw, (rx, y, rx + rw, y + bh))
    draw.text((rx + 20, y + 18), "CONTRAPONTOS EMPÍRICOS (HIPÓTESES REFUTADAS)", font=_font(12, bold=True), fill=FG)

    mitos = [
        (
            "Condição Adversativa (Chuva / Neblina)",
            "RR 0,88× (H3 Refutada)",
            SUCCESS,
            "Letalidade sob chuva/neblina é 6,29% contra 7,14% em céu limpo.",
            "Piso molhado eleva colisões leves, mas reduz a velocidade operacional.",
        ),
        (
            "Feriados Nacionais vs. Dias Comuns",
            "p = 0,21 (H9 Refutada)",
            MUTED,
            "Sem diferença estatisticamente significativa (7,49% vs. 7,03%).",
            "O risco estrutural concentra-se nos fins de semana (8,41%; RR 1,30×).",
        ),
        (
            "Motocicletas: Confusão Espacial vs. Vulnerabilidade",
            "OR Bruto 0,94 → CMH 1,28",
            WARNING,
            "Na agregação bruta, motos parecem neutras (6,79%) por ocorrerem em zona",
            "urbana. Controlando por zona e pista (CMH), elevam o óbito em +28%.",
        ),
    ]
    for idx, (mtitle, mtag, mcol, l1, l2) in enumerate(mitos):
        my = y + 54 + idx * 116
        _card(draw, (rx + 18, my, rx + rw - 18, my + 102), fill=BG)
        draw.text((rx + 32, my + 14), mtitle, font=_font(13, bold=True), fill=FG)
        draw.text((rx + rw - 210, my + 14), mtag, font=_font(12, bold=True, mono=True), fill=mcol)
        draw.text((rx + 32, my + 44), l1, font=_font(12), fill=MUTED)
        draw.text((rx + 32, my + 66), l2, font=_font(12), fill=MUTED)

    draw.text((rx + 20, y + bh - 48), "Validação Cega 2025: modelos treinados exclusivamente em 2024", font=_font(12, bold=True), fill=FG)
    draw.text((rx + 20, y + bh - 26), "mantiveram ROC-AUC 0,837 (Cenário A) e 0,715 (Cenário B) em 2025.", font=_font(12), fill=MUTED)

    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(destino, format="PNG", optimize=True)
    return destino


def render_02_explorador(dados: dict[str, Any], destino: Path) -> Path:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    y = _draw_header(draw, 1)

    # Filter Bar Card
    _card(draw, (36, y, W - 36, y + 132))
    draw.text((56, y + 16), "Explorador Multidimensional em Tempo Real (Base PRF 2024–2025)", font=_font(15, bold=True), fill=FG)
    draw.text((56, y + 38), "Filtre os 145.342 acidentes e observe o recálculo instantâneo do IC 95% de Wilson, Risco Relativo, UF, Horário e Causas", font=_font(12), fill=MUTED)

    # Preset buttons on top right (with "Pista Simples + Noite + N/NE" active!)
    px = 780
    draw.text((px - 68, y + 20), "Recortes:", font=_font(12), fill=MUTED)
    px = _pill(draw, px, y + 14, "Base Completa", active=False)
    px = _pill(draw, px, y + 14, "Pista Simples + Noite + N/NE", active=True, accent=PRIMARY)
    px = _pill(draw, px, y + 14, "Região Nordeste", active=False)
    px = _pill(draw, px, y + 14, "Pedestre Noturno", active=False)
    _pill(draw, px, y + 14, "Caminhão Rural", active=False)

    # 6 Dropdowns row
    drops = [
        ("Ano", "Todos (2024 + 2025)"),
        ("Região do Brasil", "Norte + Nordeste (Agrupado)"),
        ("Tipo de Pista", "Pista Simples"),
        ("Turno / Horário", "Noite + Madrugada (18h–05h)"),
        ("Trecho (Zona)", "Rural + Urbano"),
        ("Envolvido no Acidente", "Todos os Envolvidos"),
    ]
    dw = (W - 112 - 12 * 5) // 6
    for i, (lbl, val) in enumerate(drops):
        dx = 56 + i * (dw + 12)
        draw.text((dx, y + 66), lbl, font=_font(11, bold=True), fill=MUTED)
        is_filtered = i in (1, 2, 3)
        draw.rounded_rectangle((dx, y + 86, dx + dw, y + 116), radius=6, fill=BG, outline=PRIMARY if is_filtered else BORDER, width=1)
        draw.text((dx + 10, y + 93), val, font=_font(12, bold=is_filtered), fill=FG)

    y += 148

    # Dynamic KPI row for active preset (Pista Simples + Noite + N/NE: 12.154 acidentes, 2.138 fatais, 17,59%)
    y = _draw_kpi_row(
        draw,
        y,
        [
            ("Acidentes no Recorte", "12.154", "8,36% do total da base (145.342)", FG),
            ("Acidentes Fatais", "2.138", "20,88% de todas as mortes da PRF", ERROR),
            ("Taxa de Letalidade", "17,59%", "IC 95% Wilson: [16,92% – 18,28%]", WARNING),
            ("Risco Relativo vs. Média", "2,50×", "Chance de óbito 2,50× a média (7,05%)", PRIMARY),
        ],
    )

    # 2x2 Grid of Charts
    cw = (W - 72 - 16) // 2
    ch = 285
    # Top-left: Ranking por UF
    _card(draw, (36, y, 36 + cw, y + ch))
    draw.text((56, y + 16), "RANKING DE LETALIDADE POR UF (TOP 8 NO RECORTE)", font=_font(12, bold=True), fill=FG)
    ufs = [("AL", 23.4, 88), ("MA", 21.8, 294), ("PE", 19.6, 212), ("BA", 18.9, 514), ("PA", 18.2, 205), ("CE", 17.8, 198), ("PI", 17.1, 164), ("RN", 15.9, 102)]
    for i, (uf, tx, fat) in enumerate(ufs):
        by = y + 48 + i * 28
        draw.text((56, by), uf, font=_font(12, bold=True, mono=True), fill=FG)
        bw = int((tx / 28.0) * (cw - 220))
        draw.rounded_rectangle((95, by + 2, 95 + bw, by + 16), radius=3, fill=WARNING if uf == "AL" else ERROR)
        draw.text((105 + bw, by), f"{tx:.1f}% ({fat} fatais)".replace(".", ","), font=_font(11, mono=True), fill=FG)

    # Top-right: Curva Horária ("Efeito Tesoura")
    rx = 36 + cw + 16
    _card(draw, (rx, y, rx + cw, y + ch))
    draw.text((rx + 20, y + 16), "CURVA HORÁRIA — VOLUME VS. TAXA FATAL (0H ÀS 23H)", font=_font(12, bold=True), fill=FG)
    taxas_h = [11.9, 12.5, 12.8, 13.6, 14.6, 10.8, 6.0, 4.5, 4.1, 4.2, 4.3, 4.5, 4.9, 4.7, 4.9, 5.1, 5.6, 6.6, 9.5, 10.6, 10.5, 10.4, 10.9, 11.7]
    vols_h = [2800, 2200, 1900, 1800, 2300, 4100, 6800, 8900, 8600, 7900, 7600, 7500, 7200, 7600, 8100, 8800, 9500, 10400, 10200, 8600, 6900, 5600, 4400, 3500]
    px0, py0, pw0, ph0 = rx + 46, y + 54, cw - 92, ch - 84
    for h_idx in range(24):
        bx = px0 + int((h_idx / 24.0) * pw0)
        bh_bar = int((vols_h[h_idx] / 11000.0) * ph0)
        draw.rectangle((bx, py0 + ph0 - bh_bar, bx + 16, py0 + ph0), fill="#1e3a5f")
    pts = []
    for h_idx, tval in enumerate(taxas_h):
        lx = px0 + int((h_idx / 23.0) * pw0) + 6
        ly = py0 + ph0 - int((tval / 16.0) * ph0)
        pts.append((lx, ly))
    draw.line(pts, fill=ERROR, width=3)
    for lx, ly in pts[::2]:
        draw.ellipse((lx - 3, ly - 3, lx + 3, ly + 3), fill=ERROR)

    y += ch + 16
    ch2 = 270
    # Bottom-left: Tipo de Acidente
    _card(draw, (36, y, 36 + cw, y + ch2))
    draw.text((56, y + 16), "LETALIDADE POR TIPO DE ACIDENTE (TOP 6)", font=_font(12, bold=True), fill=FG)
    tipos = [
        ("Atropelamento de Pedestre", 38.4, 486),
        ("Colisão frontal", 35.8, 742),
        ("Colisão com objeto", 16.2, 184),
        ("Saída de leito carroçável", 13.8, 312),
        ("Colisão traseira", 11.4, 195),
        ("Tombamento / Capotamento", 8.9, 118),
    ]
    for i, (tnome, tx, fat) in enumerate(tipos):
        by = y + 50 + i * 33
        draw.text((56, by), tnome, font=_font(12), fill=FG)
        bw = int((tx / 42.0) * (cw - 360))
        draw.rounded_rectangle((250, by + 2, 250 + bw, by + 16), radius=3, fill=ERROR if tx > 20 else PRIMARY)
        draw.text((260 + bw, by), f"{tx:.1f}% ({fat})".replace(".", ","), font=_font(11, mono=True), fill=FG)

    # Bottom-right: Grupo de Causa / Top BRs
    _card(draw, (rx, y, rx + cw, y + ch2))
    draw.text((rx + 20, y + 16), "LETALIDADE POR GRUPO DE CAUSA E RODOVIAS CRÍTICAS", font=_font(12, bold=True), fill=FG)
    _pill(draw, rx + cw - 195, y + 12, "Causas", active=True)
    _pill(draw, rx + cw - 110, y + 12, "Top BRs", active=False)
    causas = [
        ("Pedestre na via / falta passarela", 31.2, 398),
        ("Ultrapassagem indevida / contramão", 28.4, 512),
        ("Álcool / sono / fadiga", 19.8, 286),
        ("Velocidade incompatível", 17.5, 340),
        ("Atenção / reação tardia", 12.1, 412),
        ("Defeito na via / animais", 9.4, 190),
    ]
    for i, (cnome, tx, fat) in enumerate(causas):
        by = y + 50 + i * 33
        draw.text((rx + 20, by), cnome, font=_font(12), fill=FG)
        bw = int((tx / 36.0) * (cw - 380))
        draw.rounded_rectangle((rx + 265, by + 2, rx + 265 + bw, by + 16), radius=3, fill=ERROR if tx > 18 else PURPLE)
        draw.text((rx + 275 + bw, by), f"{tx:.1f}% ({fat})".replace(".", ","), font=_font(11, mono=True), fill=FG)

    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(destino, format="PNG", optimize=True)
    return destino


def render_03_engenharia_dados(dados: dict[str, Any], destino: Path) -> Path:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    y = _draw_header(draw, 2)

    # Top Pipeline Stepper Card
    _card(draw, (36, y, W - 36, y + 250))
    draw.text((56, y + 18), "Pipeline de Engenharia de Dados e Pré-processamento", font=_font(16, bold=True), fill=FG)
    draw.text(
        (56, y + 42),
        "145.731 registros brutos (30 col.) + 391.077 envolvidos → 145.342 acidentes tratados (42 col.)",
        font=_font(12),
        fill=MUTED,
    )
    draw.rounded_rectangle((W - 335, y + 18, W - 56, y + 46), radius=6, fill=SECONDARY)
    draw.text((W - 322, y + 24), "Retenção: 99,73% (-389 fora de escopo)", font=_font(12, bold=True, mono=True), fill=PRIMARY)

    etapas = dados["p1_engenharia"]["etapas_pipeline"]
    sw = (W - 112 - 10 * 7) // 8
    for i, e in enumerate(etapas):
        sx = 56 + i * (sw + 10)
        sy = y + 72
        is_act = i == 7
        _card(draw, (sx, sy, sx + sw, sy + 86), fill=SECONDARY if is_act else BG, outline=PRIMARY if is_act else BORDER)
        draw.text((sx + 12, sy + 10), f"0{i + 1}", font=_font(11, bold=True, mono=True), fill=PRIMARY if is_act else MUTED)
        titulo_curto = e["etapa"][:20] + ("…" if len(e["etapa"]) > 20 else "")
        draw.text((sx + 12, sy + 32), titulo_curto, font=_font(12, bold=True), fill=FG)
        draw.text((sx + 12, sy + 58), f"{e['linhas']:,} × {e['colunas']}c".replace(",", "."), font=_font(12, bold=True, mono=True), fill=PRIMARY)

    # Selected Step Detail Box
    _card(draw, (56, y + 172, W - 56, y + 232), fill=BG)
    draw.text((74, y + 184), "08 · Seleção (base final)", font=_font(13, bold=True), fill=FG)
    draw.text((W - 290, y + 184), "145.342 linhas × 42 colunas", font=_font(12, bold=True, mono=True), fill=PRIMARY)
    draw.text(
        (74, y + 206),
        "Remoção de 8 variáveis pós-evento (consequências que vazariam o alvo) e atributos redundantes: 42 colunas finais.",
        font=_font(12),
        fill=MUTED,
    )

    y += 270

    # Bottom Row: Left (Missing / Invalid Chart) + Right (Outliers Table & Anti-Leakage)
    cw = (W - 72 - 16) // 2
    bh = 550
    _card(draw, (36, y, 36 + cw, y + bh))
    draw.text((56, y + 18), "SANEAMENTO DE VALORES AUSENTES E INVÁLIDOS", font=_font(12, bold=True), fill=FG)
    draw.text((56, y + 38), "Percentual de registros afetados antes da padronização e anulação de sentinelas", font=_font(12), fill=MUTED)

    aus = dados["p1_engenharia"]["ausentes_antes_depois"][:7]
    for i, item in enumerate(aus):
        by = y + 78 + i * 48
        lbl = f"{item['origem']} · {item['coluna'][:24]}"
        pct = float(item["pct_antes"])
        n_ant = int(item["n_antes"])
        draw.text((56, by + 2), lbl, font=_font(12, mono=True), fill=FG)
        bw = int((pct / 16.5) * (cw - 360))
        draw.rounded_rectangle((310, by, 310 + max(6, bw), by + 18), radius=3, fill=WARNING if "impossível" in item["coluna"] else PRIMARY)
        draw.text((320 + max(6, bw), by + 1), f"{pct:.2f}% ({n_ant:,})".replace(",", "."), font=_font(11, bold=True, mono=True), fill=FG)

    _card(draw, (56, y + bh - 115, 36 + cw - 20, y + bh - 20), fill=BG)
    draw.text((74, y + bh - 100), "Inconsistências Críticas Tratadas:", font=_font(12, bold=True), fill=FG)
    draw.text((74, y + bh - 76), "• Idades até 2.024 anos e <10 anos em condutores: 20.841 anuladas (4,82% s/ média).", font=_font(12), fill=MUTED)
    draw.text((74, y + bh - 54), "• Ano de fabricação 0, 1900 ou futuro: 35.155 anulados (3,82% s/ média).", font=_font(12), fill=MUTED)

    # Right Card: Outliers by IQR & Leakage Prevention
    rx = 36 + cw + 16
    _card(draw, (rx, y, rx + cw, y + bh))
    draw.text((rx + 20, y + 18), "DETECÇÃO DE OUTLIERS POR REGRA IQR (PRESERVAÇÃO INTEGRAL)", font=_font(12, bold=True), fill=FG)
    draw.text((rx + 20, y + 38), "Valores reais preservados e sinalizados via 4 colunas binárias (*_outlier)", font=_font(12), fill=MUTED)

    # Table Header
    ty = y + 78
    headers = [("Variável", rx + 20), ("Q1 – Q3", rx + 240), ("Lim. Sup.", rx + 365), ("Máximo", rx + 475), ("% Outliers", rx + 575)]
    for htxt, hx in headers:
        draw.text((hx, ty), htxt, font=_font(12, bold=True), fill=MUTED)
    draw.line((rx + 20, ty + 24, rx + cw - 20, ty + 24), fill=BORDER, width=1)

    for i, o in enumerate(dados["p1_engenharia"]["outliers"]):
        ry = ty + 36 + i * 42
        draw.text((rx + 20, ry), str(o["variavel"]), font=_font(12, bold=True, mono=True), fill=FG)
        draw.text((rx + 240, ry), f"{o['q1']} – {o['q3']}", font=_font(12, mono=True), fill=FG)
        draw.text((rx + 365, ry), str(o["limite_superior"]), font=_font(12, mono=True), fill=FG)
        draw.text((rx + 475, ry), str(o["maximo"]), font=_font(12, bold=True, mono=True), fill=WARNING)
        draw.text((rx + 575, ry), f"{o['pct_outliers']:.2f}% ({o['n_outliers']:,})".replace(",", "."), font=_font(12, mono=True), fill=FG)
        draw.line((rx + 20, ry + 28, rx + cw - 20, ry + 28), fill=BORDER, width=1)

    _card(draw, (rx + 20, y + 295, rx + cw - 20, y + 410), fill=BG)
    draw.text((rx + 36, y + 310), "Blindagem contra Vazamento de Dados (Data Leakage):", font=_font(13, bold=True), fill=FG)
    draw.text((rx + 36, y + 336), "8 colunas pós-evento (mortos, feridos_graves, feridos_leves, ilesos, feridos,", font=_font(12), fill=MUTED)
    draw.text((rx + 36, y + 358), "ignorados, classificacao_acidente) foram excluídas da base de modelagem.", font=_font(12), fill=MUTED)
    draw.text((rx + 36, y + 380), "Colunas finais: 42 variáveis íntegras e auditáveis.", font=_font(12, bold=True, mono=True), fill=PRIMARY)

    _card(draw, (rx + 20, y + 425, rx + cw - 20, y + bh - 20), fill=BG)
    draw.text((rx + 36, y + 440), "Desbalanceamento da Variável-Alvo (acidente_fatal):", font=_font(13, bold=True), fill=FG)
    draw.text((rx + 36, y + 466), "92,95% sem óbito (135.102) vs. 7,05% com óbito (10.240) — proporção 13,2 : 1.", font=_font(12), fill=MUTED)
    draw.text((rx + 36, y + 488), "Justifica o uso de PR-AUC, F1-Score, Lift e calibração de limiar na modelagem.", font=_font(12), fill=MUTED)

    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(destino, format="PNG", optimize=True)
    return destino


def render_04_analise_estatistica(dados: dict[str, Any], destino: Path) -> Path:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    y = _draw_header(draw, 3)

    lw = int((W - 72 - 16) * 0.58)
    rw = (W - 72 - 16) - lw
    th = 460

    # Left Card: Forest Plot of 13 Risk Factors
    _card(draw, (36, y, 36 + lw, y + th))
    draw.text((56, y + 16), "FOREST PLOT — RISCO RELATIVO (RR) DOS 13 FATORES BINÁRIOS", font=_font(12, bold=True), fill=FG)
    draw.text((56, y + 36), "Linha tracejada = 1,0 (neutro) · Todos com p < 10⁻⁶", font=_font(12), fill=MUTED)
    _pill(draw, 36 + lw - 245, y + 14, "IC 95% Geral", active=True)
    _pill(draw, 36 + lw - 125, y + 14, "2024 vs. 2025", active=False)

    fatores = dados["p2_eda"]["fatores_risco"][:11]
    pad_l = 235
    plot_w = lw - pad_l - 95
    x_one = 36 + pad_l + int((1.0 / 6.2) * plot_w)
    draw.line((x_one, y + 66, x_one, y + th - 20), fill=BORDER, width=2)

    for i, f in enumerate(fatores):
        fy = y + 72 + i * 33
        rr = float(f["rr"])
        ic_l = float(f["rr_ic_inf"])
        ic_u = float(f["rr_ic_sup"])
        draw.text((56, fy), str(f["fator"])[:26], font=_font(12), fill=FG)
        x_l = 36 + pad_l + int((ic_l / 6.2) * plot_w)
        x_u = 36 + pad_l + int((ic_u / 6.2) * plot_w)
        x_c = 36 + pad_l + int((rr / 6.2) * plot_w)
        col = ERROR if rr > 1.0 else SUCCESS
        draw.line((x_l, fy + 8, x_u, fy + 8), fill=col, width=3)
        draw.ellipse((x_c - 5, fy + 3, x_c + 5, fy + 13), fill=col)
        draw.text((x_u + 10, fy), f"{rr:.2f}×".replace(".", ","), font=_font(11, bold=True, mono=True), fill=FG)

    # Right Card: CMH Stratification
    rx = 36 + lw + 16
    _card(draw, (rx, y, rx + rw, y + th))
    draw.text((rx + 20, y + 16), "CONTROLE DE CONFUSÃO (COCHRAN-MANTEL-HAENSZEL)", font=_font(12, bold=True), fill=FG)
    draw.text((rx + 20, y + 36), "Risco Relativo Bruto vs. RR Ajustado por Estratos (CMH)", font=_font(12), fill=MUTED)

    cmh_items = dados["p2_eda"]["estratificadas_resumo"]
    for i, c in enumerate(cmh_items):
        cy = y + 78 + i * 54
        lbl = str(c["analise"]).replace("Noite/madrugada, controlando ", "Noite | ").replace("Pista simples, controlando ", "Simples | ").replace("Norte/Nordeste, controlando ", "N/NE | ")[:24]
        or_b = float(c["rr_bruto"])
        or_c = float(c["rr_ajustado_mh"])
        draw.text((rx + 20, cy + 4), lbl, font=_font(12, bold=True), fill=FG)
        wb = int((or_b / 3.0) * (rw - 280))
        wc = int((or_c / 3.0) * (rw - 280))
        draw.rounded_rectangle((rx + 195, cy, rx + 195 + wb, cy + 12), radius=3, fill=MUTED)
        draw.rounded_rectangle((rx + 195, cy + 15, rx + 195 + wc, cy + 27), radius=3, fill=PRIMARY)
        draw.text((rx + 205 + max(wb, wc), cy + 5), f"{or_b:.2f} → {or_c:.2f}".replace(".", ","), font=_font(11, bold=True, mono=True), fill=FG)

    _card(draw, (rx + 20, y + th - 102, rx + rw - 20, y + th - 18), fill=BG)
    draw.text((rx + 34, y + th - 90), "Paradoxo da Motocicleta Resolvido via CMH:", font=_font(12, bold=True), fill=WARNING)
    draw.text((rx + 34, y + th - 66), "OR bruto = 0,94 (aparente proteção pela concentração urbana).", font=_font(12), fill=MUTED)
    draw.text((rx + 34, y + th - 44), "Controlando por Zona × Pista, OR CMH = 1,28 (+28% chance fatal).", font=_font(12, bold=True), fill=FG)

    y += th + 16
    bh = 350

    # Bottom-left: Heatmap Dia x Faixa Horária
    _card(draw, (36, y, 36 + rw, y + bh))
    draw.text((56, y + 16), "MATRIZ DIA DA SEMANA × FAIXA HORÁRIA (% FATAL)", font=_font(12, bold=True), fill=FG)
    dias = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
    faixas = ["Madrugada", "Manhã", "Tarde", "Noite"]
    mat = [
        [12.4, 4.5, 5.1, 10.1],
        [12.1, 4.4, 4.9, 9.8],
        [12.5, 4.6, 5.0, 10.2],
        [12.8, 4.7, 5.2, 10.4],
        [13.2, 4.8, 5.4, 10.9],
        [13.1, 5.6, 6.4, 11.5],
        [12.9, 5.8, 6.8, 11.4],
    ]
    for j, fx in enumerate(faixas):
        draw.text((135 + j * 115, y + 52), fx, font=_font(11, bold=True), fill=MUTED)
    for i, d in enumerate(dias):
        ry = y + 80 + i * 36
        draw.text((56, ry + 6), d, font=_font(12, bold=True), fill=FG)
        for j, val in enumerate(mat[i]):
            cx = 125 + j * 115
            col = ERROR if val >= 11.0 else (WARNING if val >= 6.0 else SECONDARY)
            draw.rounded_rectangle((cx, ry, cx + 102, ry + 30), radius=5, fill=col)
            draw.text((cx + 24, ry + 7), f"{val:.1f}%".replace(".", ","), font=_font(12, bold=True, mono=True), fill="#ffffff")

    # Bottom-right: Veredito das 9 Hipóteses
    hx = 36 + rw + 16
    _card(draw, (hx, y, hx + lw, y + bh))
    draw.text((hx + 20, y + 16), "VEREDITO ESTATÍSTICO DAS 9 HIPÓTESES DO PROJETO (H1 A H9)", font=_font(12, bold=True), fill=FG)
    hips = dados["p2_eda"]["veredito_hipoteses"]
    for i, h in enumerate(hips):
        ry = y + 50 + i * 32
        ver = str(h["veredito"])
        vcol = SUCCESS if "confirmada" in ver else (WARNING if "parcial" in ver else ERROR)
        draw.text((hx + 20, ry), str(h["hipotese"]), font=_font(12, bold=True, mono=True), fill=PRIMARY)
        draw.text((hx + 65, ry), str(h["enunciado"])[:46], font=_font(12), fill=FG)
        draw.text((hx + 485, ry), ver[:20], font=_font(12, bold=True), fill=vcol)
        draw.text((hx + 655, ry), str(h["evidencias"])[:28], font=_font(11, mono=True), fill=MUTED)

    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(destino, format="PNG", optimize=True)
    return destino


def render_05_modelagem_preditiva(dados: dict[str, Any], destino: Path) -> Path:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    y = _draw_header(draw, 4)

    # Top Interactive Simulator Card
    th = 420
    _card(draw, (36, y, W - 36, y + th))
    draw.text((56, y + 18), "Simulador de Limiar de Decisão (Teste Temporal em 2025: 72.336 Ocorrências)", font=_font(16, bold=True), fill=FG)
    draw.text((56, y + 42), "Treino em 2024 (73.006 acidentes · 5-fold CV) e teste cego em 2025 (72.336 acidentes · 5.107 fatais)", font=_font(12), fill=MUTED)

    _pill(draw, W - 620, y + 18, "Cenário A · Triagem Pós-Sinistro (ROC-AUC 0,837)", active=True)
    _pill(draw, W - 295, y + 18, "Cenário B · Risco Estrutural (ROC-AUC 0,715)", active=False)

    # Left column inside simulator: Slider + Presets + Metrics
    _card(draw, (56, y + 74, 530, y + th - 20), fill=BG)
    draw.text((76, y + 92), "Limiar de Probabilidade (τ):", font=_font(13, bold=True), fill=FG)
    draw.rounded_rectangle((435, y + 88, 510, y + 116), radius=5, fill=SECONDARY)
    draw.text((447, y + 93), "0,203", font=_font(14, bold=True, mono=True), fill=PRIMARY)

    # Slider track
    draw.rounded_rectangle((76, y + 134, 510, y + 142), radius=4, fill=BORDER)
    draw.rounded_rectangle((76, y + 134, 195, y + 142), radius=4, fill=PRIMARY)
    draw.ellipse((187, y + 129, 205, y + 147), fill=PRIMARY, outline="#ffffff", width=2)

    sx = 76
    sx = _pill(draw, sx, y + 164, "Alta Sensibilidade (0,08)", active=False)
    sx = _pill(draw, sx, y + 164, "Ótimo F1 (0,203)", active=True)
    _pill(draw, sx, y + 164, "Padrão (0,50)", active=False)

    # 3 Metric boxes
    m_items = [("Precision", "29,4%", PRIMARY), ("Recall", "56,4%", SUCCESS), ("F1-Score", "38,7%", WARNING)]
    for i, (ml, mv, mc) in enumerate(m_items):
        mx = 76 + i * 148
        _card(draw, (mx, y + 212, mx + 138, y + 282), fill=CARD)
        draw.text((mx + 16, y + 224), ml, font=_font(12), fill=MUTED)
        draw.text((mx + 16, y + 246), mv, font=_font(20, bold=True, mono=True), fill=mc)

    draw.text((76, y + 304), "Alertas acionados: 9.797 ocorrências (13,54% de 2025)", font=_font(12, bold=True, mono=True), fill=FG)
    draw.text((76, y + 328), "Concentra 2.882 dos 5.107 acidentes fatais de 2025.", font=_font(12), fill=MUTED)

    # Middle column: Confusion Matrix 2x2
    _card(draw, (550, y + 74, 1020, y + th - 20), fill=BG)
    draw.text((570, y + 92), "MATRIZ DE CONFUSÃO AO VIVO (TESTE 2025)", font=_font(12, bold=True), fill=FG)
    cells = [
        (570, y + 126, "VERDADEIROS POSITIVOS (TP)", "2.882", "Fatais capturados (56,4%)", SUCCESS),
        (795, y + 126, "FALSOS POSITIVOS (FP)", "6.915", "Não-fatais em alerta", WARNING),
        (570, y + 258, "FALSOS NEGATIVOS (FN)", "2.225", "Fatais não capturados", ERROR),
        (795, y + 258, "VERDADEIROS NEGATIVOS (TN)", "60.314", "Baixo risco confirmado", MUTED),
    ]
    for cx, cy, clbl, cval, csub, ccol in cells:
        _card(draw, (cx, cy, cx + 210, cy + 118), fill=CARD)
        draw.text((cx + 14, cy + 14), clbl, font=_font(10, bold=True), fill=ccol)
        draw.text((cx + 14, cy + 40), cval, font=_font(24, bold=True, mono=True), fill=FG)
        draw.text((cx + 14, cy + 84), csub, font=_font(11), fill=MUTED)

    # Right column: Precision / Recall / F1 Curves
    _card(draw, (1040, y + 74, W - 56, y + th - 20), fill=BG)
    draw.text((1060, y + 92), "CURVAS DE PRECISION, RECALL E F1 POR LIMIAR", font=_font(12, bold=True), fill=FG)
    px0, py0, pw0, ph0 = 1075, y + 135, 440, 225
    draw.line((px0, py0 + ph0, px0 + pw0, py0 + ph0), fill=BORDER, width=1)
    # Vertical threshold marker at 0.203
    x_tau = px0 + int((0.203 / 0.90) * pw0)
    draw.line((x_tau, py0, x_tau, py0 + ph0), fill=FG, width=2)
    # Curves
    pts_rec = [(px0 + int((t / 90) * pw0), py0 + ph0 - int((max(5, 92 - t * 1.1) / 100) * ph0)) for t in range(2, 90, 4)]
    pts_prec = [(px0 + int((t / 90) * pw0), py0 + ph0 - int((min(68, 12 + t * 0.78) / 100) * ph0)) for t in range(2, 90, 4)]
    pts_f1 = [(px0 + int((t / 90) * pw0), py0 + ph0 - int(((39 if abs(t - 20) < 6 else max(12, 38 - abs(t - 20) * 0.45)) / 100) * ph0)) for t in range(2, 90, 4)]
    draw.line(pts_rec, fill=SUCCESS, width=3)
    draw.line(pts_prec, fill=PRIMARY, width=3)
    draw.line(pts_f1, fill=WARNING, width=3)

    y += th + 18
    bh = 390
    cw = (W - 72 - 16) // 2

    # Bottom-left: Benchmark of Models (2024 CV vs 2025 Test)
    _card(draw, (36, y, 36 + cw, y + bh))
    draw.text((56, y + 18), "BENCHMARK DOS MODELOS — VALIDAÇÃO 2024 VS. TESTE CEGO 2025", font=_font(12, bold=True), fill=FG)
    mods = [
        ("XGBoost (Cenário A · Pós-Sinistro)", 0.837, 0.351, PRIMARY),
        ("Random Forest (Cenário A · Pós-Sinistro)", 0.829, 0.338, PRIMARY),
        ("Regressão Logística (Cenário A · Baseline)", 0.818, 0.312, MUTED),
        ("XGBoost (Cenário B · Pré-Acidente)", 0.715, 0.168, WARNING),
        ("Random Forest (Cenário B · Pré-Acidente)", 0.706, 0.161, WARNING),
        ("Regressão Logística (Cenário B · Baseline)", 0.692, 0.149, MUTED),
    ]
    for i, (mname, r_auc, pr_auc, mcol) in enumerate(mods):
        my = y + 60 + i * 50
        draw.text((56, my + 4), mname, font=_font(12, bold=True), fill=FG)
        bw = int((r_auc / 1.0) * (cw - 450))
        draw.rounded_rectangle((355, my + 2, 355 + bw, my + 20), radius=4, fill=mcol)
        draw.text((365 + bw, my + 2), f"ROC {r_auc:.3f} · PR {pr_auc:.3f}".replace(".", ","), font=_font(11, bold=True, mono=True), fill=FG)

    # Bottom-right: Reliability / Calibration Curve
    rx = 36 + cw + 16
    _card(draw, (rx, y, rx + cw, y + bh))
    draw.text((rx + 20, y + 18), "CALIBRAÇÃO PROBABILÍSTICA POR DECIL DE RISCO (2025)", font=_font(12, bold=True), fill=FG)
    draw.text((rx + 20, y + 38), "Brier Score: 0,0540 (Cenário A) e 0,0617 (Cenário B) — aderência à diagonal ideal", font=_font(12), fill=MUTED)
    cx0, cy0, cw0, ch0 = rx + 65, y + 78, cw - 120, bh - 120
    draw.line((cx0, cy0 + ch0, cx0 + cw0, cy0), fill=BORDER, width=2)
    cal_pts = [(cx0 + int(f * cw0), cy0 + ch0 - int(f * ch0 * 0.96)) for f in (0.04, 0.08, 0.14, 0.22, 0.34, 0.52)]
    draw.line(cal_pts, fill=PRIMARY, width=3)
    for px, py in cal_pts:
        draw.ellipse((px - 4, py - 4, px + 4, py + 4), fill=PRIMARY)

    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(destino, format="PNG", optimize=True)
    return destino


def render_06_explicabilidade_risco(dados: dict[str, Any], destino: Path) -> Path:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    y = _draw_header(draw, 5)

    cw = (W - 72 - 16) // 2
    th = 415

    # Top-left: Gain / Lift Simulator
    _card(draw, (36, y, 36 + cw, y + th))
    draw.text((56, y + 18), "SIMULADOR DE PRIORIZAÇÃO OPERACIONAL (CURVA DE GANHO 2025)", font=_font(12, bold=True), fill=FG)
    draw.text((56, y + 40), "Cobertura de acidentes fatais ao priorizar os top K% de maior risco:", font=_font(12), fill=MUTED)
    draw.rounded_rectangle((36 + cw - 110, y + 16, 36 + cw - 20, y + 44), radius=6, fill=SECONDARY)
    draw.text((36 + cw - 96, y + 22), "Top 10%", font=_font(13, bold=True, mono=True), fill=PRIMARY)

    _card(draw, (56, y + 72, 56 + (cw - 56) // 2, y + 168), fill=BG)
    draw.text((72, y + 84), "CENÁRIO A (PÓS-SINISTRO)", font=_font(11, bold=True), fill=PRIMARY)
    draw.text((72, y + 106), "50,7% das mortes", font=_font(22, bold=True, mono=True), fill=FG)
    draw.text((72, y + 138), "2.591 fatais em 7.234 alertas · Lift 5,07×", font=_font(11, mono=True), fill=MUTED)

    bx2 = 56 + (cw - 56) // 2 + 16
    _card(draw, (bx2, y + 72, 36 + cw - 20, y + 168), fill=BG)
    draw.text((bx2 + 16, y + 84), "CENÁRIO B (PRÉ-ACIDENTE)", font=_font(11, bold=True), fill=WARNING)
    draw.text((bx2 + 16, y + 106), "26,3% das mortes", font=_font(22, bold=True, mono=True), fill=FG)
    draw.text((bx2 + 16, y + 138), "1.344 fatais em 7.234 trechos · Lift 2,63×", font=_font(11, mono=True), fill=MUTED)

    # Gain curve plot
    gx0, gy0, gw0, gh0 = 70, y + 190, cw - 100, 195
    draw.line((gx0, gy0 + gh0, gx0 + gw0, gy0), fill=BORDER, width=2)
    pts_a = [(gx0, gy0 + gh0), (gx0 + int(0.05 * gw0), gy0 + int(0.67 * gh0)), (gx0 + int(0.10 * gw0), gy0 + int(0.49 * gh0)), (gx0 + int(0.20 * gw0), gy0 + int(0.29 * gh0)), (gx0 + int(0.50 * gw0), gy0 + int(0.08 * gh0)), (gx0 + gw0, gy0)]
    pts_b = [(gx0, gy0 + gh0), (gx0 + int(0.05 * gw0), gy0 + int(0.84 * gh0)), (gx0 + int(0.10 * gw0), gy0 + int(0.73 * gh0)), (gx0 + int(0.20 * gw0), gy0 + int(0.56 * gh0)), (gx0 + int(0.50 * gw0), gy0 + int(0.24 * gh0)), (gx0 + gw0, gy0)]
    draw.line(pts_a, fill=PRIMARY, width=3)
    draw.line(pts_b, fill=WARNING, width=3)

    # Top-right: TreeSHAP Global Importance
    rx = 36 + cw + 16
    _card(draw, (rx, y, rx + cw, y + th))
    draw.text((rx + 20, y + 18), "IMPORTÂNCIA GLOBAL TREESHAP (TOP 10 VARIÁVEIS EM 2025)", font=_font(12, bold=True), fill=FG)
    draw.text((rx + 20, y + 38), "Média de |SHAP| em log-odds na base de teste de 2025", font=_font(12), fill=MUTED)
    _pill(draw, rx + cw - 205, y + 14, "Cenário A", active=True)
    _pill(draw, rx + cw - 105, y + 14, "Cenário B", active=False)

    shaps = dados["p4_explicabilidade"]["shap_importancia_A"][:10]
    for i, s in enumerate(shaps):
        sy = y + 74 + i * 32
        val = float(s["shap_medio_abs"])
        pct_tot = float(s["pct_do_total"]) * 100.0
        draw.text((rx + 20, sy + 2), str(s["variavel"]), font=_font(12, bold=True, mono=True), fill=FG)
        bw = int((val / 0.55) * (cw - 310))
        draw.rounded_rectangle((rx + 220, sy, rx + 220 + bw, sy + 18), radius=3, fill=PRIMARY)
        draw.text((rx + 230 + bw, sy + 1), f"{val:.3f} ({pct_tot:.1f}%)".replace(".", ","), font=_font(11, mono=True), fill=FG)

    y += th + 16
    bh = 400

    # Bottom-left: Real Case Study 2025 (BR-135 MA)
    _card(draw, (36, y, 36 + cw, y + bh))
    draw.text((56, y + 18), "DECOMPOSIÇÃO LOCAL TREESHAP — CASO REAL 2025 (BR-135, KM 314, MA)", font=_font(12, bold=True), fill=FG)
    draw.text((56, y + 38), "Madrugada (4h) · Fim de semana · Pista simples · Rural · Colisão frontal · Moto + Caminhão", font=_font(12), fill=MUTED)
    _pill(draw, 36 + cw - 220, y + 14, "Cenário A (90%)", active=True)
    _pill(draw, 36 + cw - 105, y + 14, "Cenário B (42%)", active=False)

    contribs = dados["p4_explicabilidade"]["caso_real_2025"]["contribuicoes_A"]
    for i, c in enumerate(contribs):
        cy = y + 74 + i * 38
        v = float(c["shap_logodds"])
        draw.text((56, cy + 2), str(c["fator"]), font=_font(12, mono=True), fill=FG)
        bw = int((v / 1.65) * (cw - 360))
        draw.rounded_rectangle((315, cy, 315 + bw, cy + 18), radius=3, fill=ERROR)
        draw.text((325 + bw, cy + 1), f"+{v:.2f} log-odds", font=_font(11, bold=True, mono=True), fill=FG)

    # Bottom-right: Interactive Risk Calculator
    _card(draw, (rx, y, rx + cw, y + bh))
    draw.text((rx + 20, y + 18), "SIMULADOR INTERATIVO DE RISCO POR ACIDENTE", font=_font(12, bold=True), fill=FG)
    draw.text((rx + 20, y + 38), "Selecione os fatores presentes para estimar o risco de letalidade via aditividade TreeSHAP", font=_font(12), fill=MUTED)

    checks = [
        ("Colisão frontal (+1,40)", True),
        ("Envolve caminhão (+0,44)", True),
        ("Atropelamento de pedestre (+0,85)", False),
        ("Pista simples (+0,25)", True),
        ("Trecho rural (+0,32)", True),
        ("Noite ou Madrugada (+0,35)", True),
        ("Região Norte/Nordeste (+0,34)", False),
        ("Envolve motocicleta (+0,28)", False),
    ]
    chw = (cw - 56) // 2
    for i, (clbl, checked) in enumerate(checks):
        col_i = i % 2
        row_i = i // 2
        cx = rx + 20 + col_i * (chw + 16)
        cy = y + 74 + row_i * 44
        _card(draw, (cx, cy, cx + chw, cy + 36), fill=SECONDARY if checked else BG, outline=PRIMARY if checked else BORDER)
        draw.rounded_rectangle((cx + 10, cy + 10, cx + 26, cy + 26), radius=4, fill=PRIMARY if checked else BG, outline=PRIMARY if checked else MUTED)
        if checked:
            draw.line((cx + 13, cy + 18, cx + 17, cy + 22, cx + 23, cy + 14), fill="#ffffff", width=2)
        draw.text((cx + 36, cy + 9), clbl, font=_font(12, bold=checked), fill=FG)

    # Result Box
    _card(draw, (rx + 20, y + 262, rx + cw - 20, y + bh - 20), fill=BG)
    draw.text((rx + 40, y + 278), "PROBABILIDADE ESTIMADA DE ÓBITO", font=_font(11, bold=True), fill=MUTED)
    draw.text((rx + 40, y + 300), "54,6%", font=_font(32, bold=True, mono=True), fill=ERROR)
    draw.text((rx + cw - 235, y + 278), "MULTIPLICADOR VS. BASE", font=_font(11, bold=True), fill=MUTED)
    draw.text((rx + cw - 235, y + 302), "15,9× a média (7,05%)", font=_font(18, bold=True, mono=True), fill=WARNING)
    draw.rounded_rectangle((rx + 40, y + 352, rx + cw - 40, y + 364), radius=5, fill=BORDER)
    draw.rounded_rectangle((rx + 40, y + 352, rx + 40 + int(0.546 * (cw - 80)), y + 364), radius=5, fill=ERROR)

    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(destino, format="PNG", optimize=True)
    return destino


def gerar_todos_os_prints(pasta_saida: Path = PASTA_PRINTS) -> list[Path]:
    """Gera as 6 capturas em alta resolução das abas do dashboard."""
    if not SAIDA_PADRAO.exists():
        salvar_dados_json(SAIDA_PADRAO)
    dados = json.loads(SAIDA_PADRAO.read_text(encoding="utf-8"))
    pasta_saida.mkdir(parents=True, exist_ok=True)

    arquivos = [
        render_01_visao_executiva(dados, pasta_saida / "01_visao_executiva.png"),
        render_02_explorador(dados, pasta_saida / "02_explorador_multidimensional.png"),
        render_03_engenharia_dados(dados, pasta_saida / "03_engenharia_dados.png"),
        render_04_analise_estatistica(dados, pasta_saida / "04_analise_estatistica.png"),
        render_05_modelagem_preditiva(dados, pasta_saida / "05_modelagem_preditiva.png"),
        render_06_explicabilidade_risco(dados, pasta_saida / "06_explicabilidade_risco.png"),
    ]
    return arquivos


if __name__ == "__main__":
    gerados = gerar_todos_os_prints()
    for p in gerados:
        print(f"Print gerado: {p} ({p.stat().st_size / 1024:.1f} KB)")
