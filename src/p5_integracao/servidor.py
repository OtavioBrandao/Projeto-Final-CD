"""Servidor web local (FastAPI / HTTP) para o Dashboard Interativo da Pessoa 5.

Não exige instalação de pacotes extras além do ambiente Python já presente.
Gera/atualiza automaticamente o dashboard e o serve em ``http://127.0.0.1:8501``.

Executar na raiz do repositório:
    python -m src.p5_integracao.servidor
"""

from __future__ import annotations

import argparse
import webbrowser
from pathlib import Path

from src.p5_integracao.dados_dashboard import SAIDA_PADRAO
from src.p5_integracao.gerar_dashboard import SAIDA_HTML_PADRAO, executar as gerar_dashboard


def criar_app():
    """Cria a aplicação FastAPI que serve o dashboard interativo e o JSON de dados."""
    from fastapi import FastAPI
    from fastapi.responses import FileResponse, HTMLResponse

    if not SAIDA_HTML_PADRAO.exists() or not SAIDA_PADRAO.exists():
        gerar_dashboard(SAIDA_HTML_PADRAO, SAIDA_PADRAO)

    app = FastAPI(title="Dashboard PRF 2024–2025 (Pessoa 5)")

    @app.get("/", response_class=HTMLResponse)
    def index():
        return SAIDA_HTML_PADRAO.read_text(encoding="utf-8")

    @app.get("/api/dados")
    def obter_dados():
        return FileResponse(SAIDA_PADRAO, media_type="application/json")

    return app


def iniciar_servidor(host: str = "127.0.0.1", porta: int = 8501, abrir_navegador: bool = True) -> None:
    """Gera os artefatos atualizados e inicia o servidor Uvicorn local."""
    import uvicorn

    gerar_dashboard(SAIDA_HTML_PADRAO, SAIDA_PADRAO)
    url = f"http://{host}:{porta}"
    print(f"Dashboard interativo disponível em: {url}")
    print(f"Arquivo HTML autônomo também salvo em: {SAIDA_HTML_PADRAO}")
    if abrir_navegador:
        webbrowser.open(url)
    app = criar_app()
    uvicorn.run(app, host=host, port=porta, log_level="info")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--porta", type=int, default=8501)
    ap.add_argument("--sem-navegador", action="store_true", help="Não abrir o navegador automaticamente")
    args = ap.parse_args()
    iniciar_servidor(args.host, args.porta, abrir_navegador=not args.sem_navegador)
