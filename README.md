# Review Intelligence — Polarité des avis clients (Projet B)

Projet du module **Intelligence Artificielle — Machine Learning** (IPSSI, Mastère Dév, Data & IA).
Équipe : **Mathieu, Navid et Meddy** (répartition des tâches : [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md)).

## Objectif

Aider la **direction de l'expérience client** à repérer automatiquement les **avis négatifs**, pour traiter en priorité les clients mécontents.
Le service prend un avis client **en anglais** (titre et texte) et renvoie sa **polarité** (positif / négatif) avec une **probabilité**. Il signale aussi les prédictions peu fiables : texte de moins de 4 mots, ou avis ambigu (probabilité entre 0,4 et 0,6).

Modèle en service : **TF-IDF (mots et paires de mots) + régression logistique** (C = 8, seuil 0,5), choisi et évalué aux Jours 1 à 3.

## Limites (à ne jamais oublier)

- Le modèle classe la **polarité** d'un avis. Il **ne détecte pas les faux avis** : polarité et authenticité sont deux problèmes différents.
- Il est entraîné sur des avis **en anglais uniquement**.
- Il n'a que **deux classes** : un avis neutre est forcé en positif ou en négatif (les avis 3 étoiles étaient exclus des données).
- C'est un modèle « sac de mots » : il comprend mal l'**ironie** (« Great, it broke on the first day ») et les **litotes** (« not bad at all »).
- Il donne la polarité, pas la **raison** du mécontentement.

## Performances (jeu de test, 6 000 avis jamais utilisés pour les réglages)

| Accuracy | Precision | Recall (positifs) | F1 | ROC AUC | Recall des négatifs |
|---|---|---|---|---|---|
| 0,903 | 0,907 | 0,897 | 0,902 | 0,965 | 0,908 |

Intervalle de confiance à 95 % de l'accuracy (bootstrap, 1 000 tirages) : **[0,895 ; 0,910]**.
Sur 3 000 avis négatifs du test, le modèle en repère **2 725** et en manque **275**.

## Structure du dépôt

```text
.
├── README.md                    ce fichier
├── CONTRIBUTIONS.md             qui a fait quoi, jour par jour
├── note_methodologique.pdf      note méthodologique (démarche, résultats, industrialisation, MLOps)
├── docs/note_methodologique.html   source de la note (le PDF est généré à partir de ce fichier)
├── requirements.txt             dépendances complètes (notebooks + application), Python 3.11
├── notebooks/tp/                cahiers exécutés : TP_J1_B, TP_J2_B, TP_J3_B
├── outputs/J1, J2, J3/          tableaux produits par les cahiers (qualité, comparaisons, segments)
├── preuves_J4/                  captures commentées de l'API et de l'interface + sortie de pytest
├── data/                        données (NON versionnées, voir « Données » ci-dessous)
└── app/                         application du Jour 4
    ├── train_model.py           entraîne et sauvegarde le pipeline complet
    ├── api/                     API FastAPI : contrat (schemas.py), prédiction et erreurs (main.py),
    │                            nettoyage partagé (features.py)
    ├── webapp/app.py            interface Streamlit (elle appelle l'API, elle ne charge pas le modèle)
    ├── tests/                   tests automatisés pytest
    ├── models/                  model.joblib (pipeline complet) + model.json (fiche du modèle)
    └── Dockerfile, docker-compose.yml   conteneurisation (bonus, voir plus bas)
```

## Installation

Prérequis : **Python 3.11** et Git.

```bash
git clone https://github.com/mathieu34/ipssi-ml-projet-b-avis-clients.git
cd ipssi-ml-projet-b-avis-clients

# Créer et activer un environnement virtuel
python -m venv .venv
.venv\Scripts\Activate.ps1            # Windows (PowerShell)
# source .venv/bin/activate           # macOS / Linux

# Installer les dépendances
python -m pip install -r requirements.txt        # tout le projet (notebooks + application)
# python -m pip install -r app/requirements.txt  # ou seulement l'application (plus léger)
```

> **Windows :** si PowerShell refuse l'activation (« l'exécution de scripts est désactivée »), lancez une fois `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, ou appelez directement `.venv\Scripts\python.exe` à la place de `python`.

### Données

Les données ne sont **pas versionnées** (volume). Le modèle déjà entraîné (`app/models/model.joblib`) est fourni : **l'API, l'interface et les tests fonctionnent sans les données**. Elles ne sont nécessaires que pour ré-entraîner le modèle ou ré-exécuter les cahiers.

- Source : [Hugging Face `fancyzhx/amazon_polarity`](https://huggingface.co/datasets/fancyzhx/amazon_polarity) (Zhang, Zhao, LeCun, 2015), licence Apache 2.0.
- Fichier attendu : `data/processed/projet_B/amazon_reviews_30k.csv` (colonnes `label`, `title`, `content`). Il s'agit de l'échantillon de 30 000 avis (15 000 par classe) fourni dans le kit du module : copiez le dossier `data/` du kit à la racine du dépôt.

## Lancement, dans l'ordre

Toutes les commandes se lancent **depuis le dossier `app/`**, avec l'environnement activé.

```bash
cd app
```

**1. Entraîner et sauvegarder le modèle** (facultatif : le modèle est déjà fourni ; nécessite les données)

```bash
python train_model.py
```

Sortie attendue : `Métriques de test : {'accuracy': 0.9028, 'precision': 0.9073, 'recall': 0.8973, 'f1': 0.9023, 'roc_auc': 0.9653}`.
Le script écrit `models/model.joblib` (le pipeline complet : nettoyage + TF-IDF + régression logistique) et `models/model.json` (version, date, versions de Python et scikit-learn, empreinte SHA-256 des données, seuil, métriques, limites).

Vérification du rechargement dans un autre processus :

```bash
python -c "import joblib; m = joblib.load('models/model.joblib'); print(type(m))"
# <class 'sklearn.pipeline.Pipeline'>
```

**2. Lancer l'API** (premier terminal, à laisser ouvert)

```bash
uvicorn api.main:app --reload
```

Documentation interactive : <http://127.0.0.1:8000/docs>

| Méthode | Route | Rôle |
|---|---|---|
| GET | `/health` | état du service et du modèle |
| POST | `/predict` | prédit la polarité d'un avis `{"text": "..."}` (3 à 5 000 caractères) |
| GET | `/model-info` | fiche du modèle (`model.json`) ; 503 si le modèle est absent |

**3. Lancer l'interface** (second terminal, environnement activé, dossier `app/`)

```bash
streamlit run webapp/app.py
```

Interface : <http://localhost:8501>. Elle propose trois pages (analyse, historique, statistiques) et un mode sombre.
Si l'API n'est pas lancée, l'interface l'indique clairement sans planter.

**4. Lancer les tests**

```bash
pytest -q
pytest -q -p no:asyncio   # si une ancienne version de pytest-asyncio fait planter pytest au chargement
```

Résultat : `11 passed` (tests 4.5.a à 4.5.f, bonus compris). Sortie complète : [`preuves_J4/pytest.txt`](preuves_J4/pytest.txt).

## Exemple de requête

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{"text": "Great product"}'
```

Réponse réelle :

```json
{"sentiment":"positive","positive_probability":1.0,"model_version":"1.0.0","warnings":["prédiction peu fiable"]}
```

L'avertissement vient du texte trop court (2 mots, moins de 4).

Avec un avis négatif :

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{"text": "Terrible quality, it broke after two days. Do not buy this."}'
```

```json
{"sentiment":"negative","positive_probability":0.0007,"model_version":"1.0.0","warnings":[]}
```

Requête invalide (texte trop court) → **422** :

```json
{"detail":[{"type":"string_too_short","loc":["body","text"],"msg":"String should have at least 3 characters","input":"ok","ctx":{"min_length":3}}]}
```

> **PowerShell :** remplacez `curl` par `curl.exe` et échappez les guillemets intérieurs (`-d '{\"text\": \"Great product\"}'`), ou utilisez la page `/docs`.

Codes renvoyés par l'API : **200** succès ; **422** requête hors contrat (texte trop court, trop long, vide, champ manquant ou en trop) ; **503** modèle non chargé ; **500** erreur interne (message générique, détail dans les journaux du serveur).

## Conteneurs (bonus, non testé)

Les fichiers `app/Dockerfile` et `app/docker-compose.yml` lancent l'API et l'interface dans deux conteneurs :

```bash
cd app
docker compose up --build            # interface : http://localhost:8501 ; API : http://localhost:8000/docs
docker compose down --rmi local      # arrêt et nettoyage
```

## Documents

- [`note_methodologique.pdf`](note_methodologique.pdf) : contexte, données, démarche, résultats, modèle retenu, industrialisation, limites et MLOps, questions de recul.
- [`preuves_J4/README.md`](preuves_J4/README.md) : captures commentées de l'API (`/docs`) et de l'interface.
- [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) : répartition du travail.
