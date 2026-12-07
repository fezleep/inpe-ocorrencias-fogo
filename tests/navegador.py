"""Executar da raiz com python -m tests.navegador (Chrome instalado)."""
import json
import threading

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

from app import app
from src.inpe_ocorrencias_fogo.pipeline import ROOT

dados = json.loads((ROOT / "static/ocorrencias.json").read_text(encoding="utf8"))
focos_dia = [f for f in dados["focos"]["features"] if f["properties"]["utc"][8:10] == "02"]
servidor = make_server("127.0.0.1", 0, app)
threading.Thread(target=servidor.serve_forever, daemon=True).start()
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width":1280,"height":840})
        erros = []
        page.on("pageerror", lambda e: erros.append(str(e)))
        page.goto(f"http://127.0.0.1:{servidor.server_port}/")
        page.wait_for_selector(".leaflet-interactive")
        assert page.locator("#total").inner_text() == "82 agrupamentos no período"
        page.screenshot(path=ROOT / "docs/capturas/grupos.png")
        page.select_option("#dia","02")
        grupos = {f["properties"]["grupo"] for f in focos_dia} - {None}
        assert page.locator("#total").inner_text() == f"{len(grupos)} agrupamentos no período"
        page.select_option("#camada","focos")
        assert len(focos_dia) == page.locator("path.leaflet-interactive").count()
        page.locator("path.leaflet-interactive").last.dispatch_event("click")
        page.wait_for_selector(".leaflet-popup-content")
        popup = page.locator(".leaflet-popup-content").inner_text()
        assert all(a in popup for a in ["UTC","Satélite","Bioma","Município","Potência"])
        page.screenshot(path=ROOT / "docs/capturas/foco.png")
        page.set_viewport_size({"width":390,"height":844})
        page.wait_for_timeout(300)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=ROOT / "docs/capturas/mobile.png",full_page=True)
        assert not erros, erros
        print(f"Chrome: filtros, popup e largura móvel verificados; dia 02: {len(focos_dia)} focos, {len(grupos)} grupos")
        browser.close()
finally:
    servidor.shutdown()
