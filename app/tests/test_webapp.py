"""
Test de l'interface Streamlit sans navigateur (streamlit.testing.v1.AppTest) — Jour 4, étape 4.5.f (bonus).

Cas testé : l'API n'est pas joignable -> l'interface affiche un message clair et ne plante pas.
"""
from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "webapp" / "app.py")


# TODO 4.5.f — (bonus) Avec AppTest, vérifier que l'interface affiche un message d'erreur quand l'API est arrêtée.

def test_webapp_api_arretee(monkeypatch):
    monkeypatch.setenv("API_URL", "http://127.0.0.1:9")
    at = AppTest.from_file(APP, default_timeout=30).run()

    assert not at.exception  # l'interface n'a pas planté
    assert any("injoignable" in e.value for e in at.error)  # message clair affiché
