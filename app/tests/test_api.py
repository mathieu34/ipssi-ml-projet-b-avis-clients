"""
Tests automatisés de l'API — Jour 4, activité 4.5.

Lancement (depuis app/, après python train_model.py) :
    pytest -q
TestClient appelle l'API sans lancer de serveur.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import app, model

client = TestClient(app)
avec_modele = pytest.mark.skipif(model is None, reason="modèle absent : lancez python train_model.py")

EXEMPLE = {"text": "Great product, works exactly as described. Fast delivery."}


def test_health():
    """Fourni."""
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


# TODO 4.5.a — Test d'une prédiction valide : statut 200, format de la réponse, bornes de la valeur prédite.
# TODO 4.5.b — Test d'une valeur hors bornes -> 422.
# TODO 4.5.c — Test d'un champ manquant -> 422.
# TODO 4.5.d — Test d'un champ en trop -> 422.
# TODO 4.5.e — Test de cohérence métier (voir le document de TP).


# 4.5.a — Prédiction valide
@avec_modele
def test_prediction_valide():
    r = client.post("/predict", json=EXEMPLE)

    assert r.status_code == 200

    data = r.json()

    assert "sentiment" in data
    assert "positive_probability" in data
    assert "model_version" in data
    assert "warnings" in data

    assert data["sentiment"] in {"positive", "negative"}
    assert 0 <= data["positive_probability"] <= 1


# 4.5.b — Valeurs hors bornes
@pytest.mark.parametrize(
    "texte",
    [
        "ok",
        "a" * 5001,
        "     "
    ]
)
def test_valeurs_hors_bornes(texte):
    r = client.post("/predict", json={"text": texte})

    assert r.status_code == 422


# 4.5.c — Champ manquant
def test_champ_manquant():
    r = client.post("/predict", json={})

    assert r.status_code == 422


# 4.5.d — Champ supplémentaire
def test_champ_supplementaire():
    r = client.post(
        "/predict",
        json={
            "text": "Great product!",
            "label": "positive"
        }
    )

    assert r.status_code == 422


# 4.5.e — Cohérence métier : avis positif
@avec_modele
def test_avis_positif():
    r = client.post(
        "/predict",
        json={
            "text": "This product is excellent and absolutely wonderful!"
        }
    )

    assert r.status_code == 200
    assert r.json()["sentiment"] == "positive"


# 4.5.e — Cohérence métier : avis négatif
@avec_modele
def test_avis_negatif():
    r = client.post(
        "/predict",
        json={
            "text": "This product is terrible and extremely disappointing!"
        }
    )

    assert r.status_code == 200
    assert r.json()["sentiment"] == "negative"


# 4.5.e — Avertissement pour un texte d'un mot
@avec_modele
def test_avertissement_texte_court():
    r = client.post(
        "/predict",
        json={"text": "Excellent"}
    )

    assert r.status_code == 200
    assert "prédiction peu fiable" in r.json()["warnings"]

