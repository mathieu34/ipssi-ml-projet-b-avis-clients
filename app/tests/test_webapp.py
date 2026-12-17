"""
Test de l'interface Streamlit sans navigateur (streamlit.testing.v1.AppTest) — Jour 4, étape 4.5.f (bonus).

Cas testé : l'API n'est pas joignable -> l'interface affiche un message clair et ne plante pas.
"""
from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "webapp" / "app.py")


# TODO 4.5.f — (bonus) Avec AppTest, vérifier que l'interface affiche un message d'erreur quand l'API est arrêtée.
@pytest.mark.skip(reason="bonus 4.5.f à écrire")
def test_webapp_api_arretee(monkeypatch):
    # Simuler une API inaccessible
    monkeypatch.setenv(
        "API_URL",
        "http://127.0.0.1:9"
    )

    # Exécuter l'application sans navigateur
    at = AppTest.from_file(
        APP,
        default_timeout=30
    ).run()

    # Vérifier que Streamlit ne plante pas
    assert not at.exception

    # Vérifier qu'un message d'erreur est affiché
    assert any(
        "injoignable" in erreur.value.lower()
        for erreur in at.error
    )
