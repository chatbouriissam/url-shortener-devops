# URL Shortener DevOps

API REST FastAPI permettant de raccourcir une URL, d'effectuer une redirection HTTP 307
et de consulter les statistiques d'une courte URL. Le projet couvre Docker, Docker Compose,
GitHub Actions, observabilité, sécurité SAST/DAST et Kubernetes.

## Architecture

- API FastAPI sur le port 8000
- Métriques Prometheus exposees sur `/metrics`
- Logs JSON structurés avec `trace_id`
- OpenTelemetry vers Jaeger pour Compose
- Prometheus pour la collecte des métriques
- Grafana pour les tableaux de bord
- GitHub Actions pour les tests, scans et publication
- Kind pour le déploiement Kubernetes local et éphémère

## Prérequis

- Python 3.12
- Docker Desktop
- Git
- `kubectl` et `kind`
- Optionnel : accès Docker Hub pour publier l'image

## Installation locale

```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
python -m pytest -v
ruff check .
```

## Lancer l'application

```cmd
uvicorn app.main:app --host 0.0.0.0 --port 8000 --no-access-log
```

Endpoints :

```cmd
curl http://localhost:8000/health
curl -X POST http://localhost:8000/shorten ^
  -H "Content-Type: application/json" ^
  -d "{\"url\":\"https://example.com\"}"
curl http://localhost:8000/stats/<code>
curl -I http://localhost:8000/<code>
curl http://localhost:8000/metrics
```

## Docker

```cmd
docker build -t url-shortener .
docker run --rm -p 8000:8000 url-shortener
docker push chatbouriissam/url-shortener:latest
```

`Dockerfile` utilise Python 3.12-slim et démarre avec l'utilisateur non-root `appuser`.

## Docker Compose

```cmd
docker compose up -d --build
docker compose ps
docker compose down
```

Services : API (8000), Jaeger (16686), Prometheus (9090) et Grafana (3000).

## CI/CD

Le workflow CI exécute le lint, 14 tests, Bandit, Trivy, ZAP, puis publie l'image sur Docker Hub
pour les pushes vers `main`. Le workflow CD crée un cluster Kind éphémère, déploie les manifestes,
effectue un smoke test et lance ZAP.

Les secrets GitHub requis sont `DOCKERHUB_USERNAME` et `DOCKERHUB_TOKEN`.

## Observabilité

- Prometheus : http://localhost:9090
- Grafana : http://localhost:3000
- Jaeger : http://localhost:16686
- Métriques : http://localhost:8000/metrics

Le modèle de route est utilisé comme label `path`, jamais l'URL brute. Cela limite la cardinalité.
Le middleware ajoute `trace_id` aux logs applicatifs lorsque le contexte OpenTelemetry est valide.

## Sécurité

- Bandit analyse le code Python.
- Trivy analyse l'image Docker avec une version épinglée.
- ZAP exécute un baseline scan et un API scan OpenAPI.
- Les réponses contiennent des en-têtes de sécurité simples.
- Les dépendances runtime sont épinglées dans `requirements.txt`.

## Kubernetes local

```cmd
kind create cluster --name url-shortener-local
kubectl apply -f k8s/
kubectl rollout status deployment/url-shortener --timeout=120s
kubectl get pods,svc -o wide
kubectl port-forward service/url-shortener 8000:8000
kubectl delete pod <pod-name>
kubectl get pods -w
```

Le déploiement possède deux réplicas, des probes `/health`, des requests/limits,
un contexte de sécurité non-root et une image Docker épinglée.

Jaeger n'est pas déployé dans Kind : l'auto-configuration OTLP et l'export OTLP sont désactivés
dans le manifeste pour éviter les erreurs de connexion.

## Structure

```text
app/                 API et observabilité
tests/               Tests API, logs et traçage
k8s/                 Deployment et Service
monitoring/          Prometheus et Grafana
.github/workflows/   CI et CD
docs/evidence/       Rapports et sorties de validation
scripts/             Setup GitHub et trafic
```