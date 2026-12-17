"""
API REST de prédiction — Jour 4, activités 4.2 et 4.3.

Lancement (depuis le dossier app/, après python train_model.py) :
    uvicorn api.main:app --reload
Documentation interactive : http://127.0.0.1:8000/docs
"""
from __future__ import annotations

import json
import logging
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from .schemas import PredictionInput, PredictionOutput

BASE = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE / "models" / "model.joblib"
META_PATH = BASE / "models" / "model.json"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s — %(message)s")
log = logging.getLogger("api")

app = FastAPI(title="API — polarité d'un avis client (projet B)", version="1.0.0")

# Le modèle est chargé UNE fois au démarrage ; s'il est absent, l'API démarre quand même (/health le signale).
model = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None
meta = json.loads(META_PATH.read_text(encoding="utf-8")) if META_PATH.exists() else {"model_version": "absent"}


@app.get("/health")
def health() -> dict:
    """Fourni : état du service."""
    return {"status": "ok", "model_loaded": model is not None, "model_version": meta.get("model_version")}


def modele_disponible():
    """Vérifie que le pipeline est chargé."""
    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Modèle non chargé : lancez d'abord python train_model.py"
        )

@app.exception_handler(Exception)
async def gestionnaire_erreurs(request: Request, exc: Exception):
    """Journalise les erreurs internes sans exposer la trace au client."""
    log.exception("Erreur interne sur %s", request.url.path)

    return JSONResponse(
        status_code=500,
        content={
            "detail": "Une erreur interne est survenue."
        }
    )

# TODO 4.3.a — Gestion des erreurs : 503 si le modèle est absent, 400 pour une règle métier,
#              gestionnaire global qui renvoie un 500 générique et journalise la trace côté serveur.


@app.post("/predict", response_model=PredictionOutput)
def predict(payload: PredictionInput) -> PredictionOutput:
    # TODO 4.2.b — Construire l'entrée du modèle, prédire, appliquer le seuil, renvoyer PredictionOutput.
    # TODO 4.2.c — Ajouter les avertissements métier (voir le document de TP).
    # Vérification de la disponibilité du modèle
    modele_disponible()

    # Prédiction de la probabilité positive
    proba = float(model.predict_proba([payload.text])[0, 1])

    # Classification selon le seuil de 0.5
    sentiment = "positive" if proba >= 0.5 else "negative"

    # Avertissements métier
    warnings = []

    # Texte de moins de 4 mots
    if len(payload.text.split()) < 4:
        warnings.append("prédiction peu fiable")

    # Probabilité ambiguë
    if 0.4 <= proba <= 0.6:
        warnings.append("avis ambigu")

    # Construction de la réponse
    return PredictionOutput(
        sentiment=sentiment,
        positive_probability=round(proba, 4),
        model_version=meta.get("model_version", "unknown"),
        warnings=warnings
    )


# Complémentaire C4.1 — fiche du modèle
@app.get("/model-info")
def model_info() -> dict:
    """Renvoie la fiche du modèle (models/model.json) ; 503 si le modèle est absent."""
    modele_disponible()
    if not META_PATH.exists():
        raise HTTPException(status_code=503, detail="Fiche du modèle absente : lancez python train_model.py")
    return meta
