# Rapport du projet URL Shortener DevOps

## Architecture et outils

Le projet est une API REST FastAPI légère qui raccourcit une URL HTTP/HTTPS, redirige avec
307 et expose les statistiques. Le stockage est volontairement en mémoire. Docker produit
une image slim exécutée par un utilisateur non-root. Docker Compose assemble l'API avec
Jaeger, Prometheus et Grafana. Kubernetes utilise un Deployment à deux réplicas et un
Service ClusterIP.

GitHub Actions fournit le CI/CD : lint et tests, Bandit, Trivy, ZAP, publication Docker Hub,
puis cluster Kind éphémère pour validation CD. Une issue, une branche et une PR sont utilisées
pour chaque étape fonctionnelle.

## Observabilité

Prometheus collecte les compteurs `http_requests_total` et l'histogramme
`http_request_duration_seconds`. Le label `path` représente le modèle de route, pas une valeur
variable. Cette cardinalité limitée évite une explosion du nombre de séries.

Les logs sont des objets JSON contenant l'heure, niveau, méthode, route, URL, statut,
durée et `trace_id`. `/health` et `/metrics` sont exclus des requêtes bruitantes. Les traces
OpenTelemetry sont exportées vers Jaeger en Compose. Le `trace_id` relie un log à sa trace.

## Sécurité

Bandit vérifie les vulnérabilités de code et Trivy les vulnérabilités d'image. ZAP réalise
des scans baseline et OpenAPI. Les alertes ont été triées dans `docs/evidence/dast-triage.md`.
Des en-têtes simples ont été ajoutés : `X-Content-Type-Options`, `X-Frame-Options`,
`Referrer-Policy` et `Cross-Origin-Resource-Policy`.

Les logs JSON utilisent `json.dumps` pour éviter l'injection de caractères de mise en forme.
Les URLs sont limitées aux schémas `http` et `https`. La validation rejette donc `javascript:`
et `file:`. Les versions sont épinglées et l'image conteneur utilise un utilisateur non-root.

## Kubernetes

Le Deployment possède readiness/liveness probes sur `/health`, deux réplicas, requests/limits
et un `securityContext` non-root avec `seccompProfile`. Le service expose le port 8000
en ClusterIP. L'image est référencée par un tag SHA précis, pas uniquement `latest`.

Jaeger n'est pas déployé dans Kind. Dans ce contexte, la télémétrie OTLP est désactivée
avec `FASTAPI_OTEL_AUTO_CONFIGURE=false` et `OTEL_SDK_DISABLED=true`.

## Leçons apprises

Les métriques mesurent globalement l'activité, les logs donnent le contexte d'un événement
et les traces suivent une requête distribuée. Le `trace_id` est le lien entre logs et traces.

L'incident du tag redirigé `trivy-action` a montré qu'il faut contrôler les dépendances tierces.
Les actions peuvent être remplacées par des commandes Docker avec une image versionnée.
Jaeger v2 est la version récente, mais le dépôt Compose utilise explicitement la version
`1.76.0` vérifiée. Épingler les versions assure des pipelines reproductibles.
