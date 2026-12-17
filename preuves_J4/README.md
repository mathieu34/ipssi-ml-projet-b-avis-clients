# Preuves du Jour 4

> Les tâches du J4 ont été réparties entre plusieurs membres du groupe, qui ont travaillé en parallèle. Ces captures ont été faites sur la version locale de l'un d'eux, avant la fusion. Le code fusionné et le modèle produit par `train_model.py` (4.1) donnent les mêmes résultats. Seuls deux détails diffèrent : l'exemple du schéma (`"This product is amazing and I love it!"`) et `model_version: "1.0.0"`.

## 4.2.a — Contrat d'entrée affiché dans /docs

![Schéma PredictionInput](4.2.a_schema_PredictionInput.png)

`/docs` (section Schemas, `PredictionInput`) montre que le contrat déclaré dans `app/api/schemas.py` est bien pris en compte :
- `text` est obligatoire (`*`), de type `string`, borné à `[3, 5000] characters` (`Field(min_length=3, max_length=5000)`) ;
- `Additional properties: forbidden` : tout champ en trop (par exemple `label`) sera refusé (`extra="forbid"`) ;
- l'exemple déclaré dans `json_schema_extra` est affiché.

Le refus d'un texte composé uniquement d'espaces (validateur `pas_vide`) n'apparaît pas dans le schéma : il sera vérifié par la recette 4.3.b et le test 4.5.b.

## 4.3.b — Recette manuelle de POST /predict dans /docs

API lancée avec `uvicorn api.main:app --reload` (depuis `app/`), requêtes envoyées par « Try it out ».

### 1. Requête valide → 200

![Requête valide](4.3.b_1_valide.png)

Corps : l'exemple du schéma, `{"text": "Great product, works exactly as described."}`.
Réponse 200 au format `PredictionOutput` : `sentiment: "positive"`, `positive_probability: 0.9995`, `warnings: []` (texte de plus de 4 mots, probabilité hors de la zone ambiguë 0,4–0,6).
`model_version: "absent"` : capture faite avec une copie provisoire du modèle du J3, avant la génération de `models/model.json` par `train_model.py`.

### 2. Valeur hors bornes → 422

![Texte trop court](4.3.b_2_hors_bornes.png)

Corps : `{"text": "ok"}` (2 caractères).
Réponse 422 `string_too_short` sur `body.text`, « String should have at least 3 characters » : la borne `min_length=3` du schéma refuse la requête **avant** toute prédiction.

### 3. Champ manquant → 422

![Champ manquant](4.3.b_3_champ_manquant.png)

Corps : `{}`.
Réponse 422 `missing` sur `body.text`, « Field required » : `text` est obligatoire (pas de valeur par défaut dans `PredictionInput`).

### 4. Champ en trop → 422

![Champ en trop](4.3.b_4_champ_en_trop.png)

Corps : `{"text": "Great product, works exactly as described.", "label": 1}`.
Réponse 422 `extra_forbidden` sur `body.label`, « Extra inputs are not permitted » : `extra="forbid"` refuse tout champ non déclaré. Ici, c'est la **cible** envoyée par erreur par le client, signe d'un appel mal construit.

### Bilan

Les quatre cas donnent le résultat attendu par le TP (200 `positive` ; 422 trop court ; 422 `missing` ; 422 `extra_forbidden`). Les trois refus sont produits par la validation Pydantic, avant l'appel au modèle : aucun code n'est nécessaire dans `main.py` pour les 422.

## 4.4 — Interface Streamlit connectée à l'API

API lancée avec `uvicorn api.main:app` et interface avec `streamlit run webapp/app.py` (depuis `app/`). L'interface ne charge jamais le modèle : chaque résultat vient de `POST /predict`, et la fiche affichée (« Modèle », « Performance test ») vient de `GET /model-info` (bonus C4.1).

### 1. Prédiction positive (4.4.a et 4.4.b)

![Prédiction positive](4.4_1_prediction_positive.png)

Avis d'exemple pré-rempli (4.4.a). Au clic, le résultat est affiché avec `st.metric` : sentiment « Positif », probabilité, badge de confiance, barre de probabilité et version du modèle (4.4.b). L'encadré bleu des limites du modèle est affiché en permanence (4.4.d).

### 2. Prédiction négative, mode sombre

![Prédiction négative en mode sombre](4.4_2_prediction_negative_mode_sombre.png)

Avis clairement négatif classé « Négatif » (probabilité positive 0,0 %). L'interrupteur « Mode sombre » change uniquement l'affichage.

### 3. Avertissement métier : texte trop court

![Avertissement texte court](4.4_3_avertissement_texte_court.png)

Un seul mot (`great`) : la prédiction est renvoyée, mais l'avertissement « prédiction peu fiable » de l'API (moins de 4 mots, 4.2.c) est affiché avec `st.warning`.

### 4. Saisie refusée : 422 (4.4.c)

![Saisie refusée](4.4_4_saisie_refusee_422.png)

Texte `ok` (2 caractères) : l'API renvoie 422 et l'interface affiche le champ refusé (`body → text`) et la raison, sans planter.

### 5. Historique de la session

![Historique](4.4_5_historique.png)

Les analyses de la session, la plus récente en haut. On retrouve deux limites vues au J3 (3.3.d) : l'avis neutre « It does the job… » est forcé dans la classe positive.

### 6. Statistiques de la session

![Statistiques](4.4_6_statistiques.png)

Nombre d'avis analysés, part de positifs, probabilité moyenne, répartition des sentiments et des niveaux de confiance.

### 7. API arrêtée : message clair (test T4.6, 4.4.c)

![API arrêtée](4.4_7_api_arretee_T4.6.png)

API arrêtée puis page rechargée : l'interface ne plante pas. Elle affiche « API injoignable » avec l'adresse et la commande de lancement, l'état « API hors ligne » et des cartes « Indisponible ».

## 4.5 — Tests automatisés (`pytest.txt`)

Sortie complète de `pytest -q -p no:asyncio`, lancé depuis `app/` : [`pytest.txt`](pytest.txt). Résultat : **11 passed** (tests 4.5.a à 4.5.f, bonus compris), ce qui dépasse le minimum de 6 tests verts exigé (T4.6). Le seul avertissement est une dépréciation interne à Starlette (`httpx`), sans lien avec notre code.

## 4.5.f (bonus) — Test de l'interface sans navigateur

Test `app/tests/test_webapp.py::test_webapp_api_arretee`, lancé depuis `app/` avec `pytest -q -p no:asyncio tests/test_webapp.py`. L'option `-p no:asyncio` désactive le plugin `pytest-asyncio` 0.23.6, présent dans l'environnement mais incompatible avec pytest 9.2.0. Le projet ne l'utilise pas.

Principe :
- `monkeypatch.setenv("API_URL", "http://127.0.0.1:9")` fait pointer l'interface vers un port toujours fermé : on simule une API arrêtée, quel que soit l'état de la machine ;
- `AppTest.from_file(APP, default_timeout=30).run()` exécute `webapp/app.py` sans navigateur. L'interface appelle `/health` dès le chargement, donc aucun clic n'est nécessaire ;
- `assert not at.exception` vérifie que l'interface ne plante pas ;
- `assert any("injoignable" in e.value for e in at.error)` vérifie qu'un message d'erreur clair est affiché.

![Test 4.5.f avant la 4.4.c](4.5.f_test_webapp_avant_4.4.c.png)

**Avant la 4.4.c, le test échouait, comme attendu** (capture ci-dessus). Le test a été écrit en parallèle de l'interface. À ce moment, l'appel `requests` vers le port 9 levait une `ConnectionRefusedError` que rien n'attrapait : l'interface plantait, et `assert not at.exception` l'a détecté. Le test remplit donc bien son rôle : il échoue quand l'interface ne gère pas l'API arrêtée.

![Test 4.5.f après la 4.4.c](4.5.f_test_webapp_apres_4.4.c.png)

**Après la fusion avec la 4.4.c, le test passe** (`1 passed`). `appeler_api` attrape maintenant `requests.exceptions.RequestException` et affiche « API injoignable à l'adresse … » avec la commande de lancement. Avec ce test, la suite complète `pytest -q -p no:asyncio` donne **11 passed** (tests 4.5.a à 4.5.f), le résultat de la correction de référence.
