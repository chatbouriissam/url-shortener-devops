# Présentation - URL Shortener DevOps

Durée cible : 10 minutes.

## 1. Introduction (45 s)

Présenter le sujet, les livrables, le dépôt public et l'objectif de bout en bout.

Notes : expliquer qu'il s'agit d'un exercice individuel DevOps avec une API volontairement petite.

## 2. Architecture (1 min)

Montrer le schéma : utilisateur -> Service Kubernetes/API -> métriques Prometheus ->
Grafana; logs/trace vers OpenTelemetry/Jaeger; CI/CD vers Docker Hub.

## 3. Backend (1 min)

Montrer `POST /shorten`, `GET /health`, redirection 307 et `/stats/{code}`.
Expliquer la validation stricte HTTP/HTTPS.

## 4. Tests et qualité (1 min)

Exécuter `ruff check .` et `python -m pytest -v`.
Annoncer les 14 tests et expliquer les tests logs, spans et API.

## 5. Conteneurisation (1 min)

Montrer `Dockerfile`, build, utilisateur non-root et image Docker Hub avec tag SHA et `latest`.

## 6. CI/CD (1 min)

Montrer les jobs test, SAST, Docker, DAST et publish. Expliquer ensuite CD avec cluster Kind
éphémère, nécessaire parce que le runner GitHub ne peut pas joindre le Kubernetes du PC.

## 7. Observabilité (1 min)

Ouvrir Grafana, Prometheus et Jaeger. Montrer un dashboard, les logs JSON et un `trace_id`
commun entre log et trace.

## 8. Sécurité (1 min)

Présenter Bandit, Trivy et ZAP. Dire qu'il faut distinguer vrai problème et faux positif,
donner l'exemple des en-têtes HTTP ajoutés.

## 9. Kubernetes (1 min)

Exécuter `kubectl get pods,svc`, montrer deux réplicas, puis supprimer un pod et montrer sa
recréation. Expliquer probes, resources et securityContext.

## 10. Démonstration finale et conclusion (30 s)

Ordre conseillé :

1. `docker compose ps`
2. `curl /health`
3. `POST /shorten`
4. Grafana
5. `kubectl get pods,svc`
6. suppression/recréation d'un pod

Plan B : utiliser les sorties enregistrées dans `docs/evidence/` et les rapports ZAP si Docker
Desktop ou le réseau est indisponible.
