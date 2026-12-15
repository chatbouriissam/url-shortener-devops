# Questions probables du professeur

1. **Pourquoi FastAPI ?** Interface rapide, validation Pydantic, OpenAPI et typage.
2. **Pourquoi une mémoire en stockage ?** Exercice individuel simple; aucune base n'était exigée.
3. **Comment valide-t-on une URL ?** `urlparse` vérifie le schéma HTTP/HTTPS et un domaine.
4. **Pourquoi rejeter `javascript:` ?** Cela empêche les redirections ou scripts non HTTP.
5. **Pourquoi rejeter `file:` ?** Cette origine locale n'est pas une URL web autorisée.
6. **Qu'est-ce que CI ?** Automatiser build, tests et analyses sur les changements.
7. **Qu'est-ce que CD ?** Déployer automatiquement une version validée dans une cible Kubernetes.
8. **Différence CI/CD ?** CI produit/valide; CD déploie.
9. **Différence SAST/DAST ?** SAST lit le code; DAST teste l'application en fonctionnement.
10. **Pourquoi Bandit ?** Il détecte des anti-patterns en Python.
11. **Pourquoi Trivy ?** Il analyse les vulnérabilités de l'image et de ses paquets.
12. **Pourquoi ZAP ?** Il recherche des problèmes HTTP/API sur une application active.
13. **Comment lire les alertes ZAP ?** Vérifier sévérité, preuve, repro, vrai problème/faux positif.
14. **Pourquoi les trois piliers d'observabilité ?** Métriques pour l'agrégation, logs pour le détail, traces pour le chemin.
15. **Comment les relie-t-on ?** Le `trace_id` apparaît dans certains logs et dans la trace.
16. **Pourquoi des labels faibles en cardinalité ?** Éviter des millions de séries Prometheus.
17. **Pourquoi utiliser le modèle de route ?** Le label reste `/stats/{code}` au lieu du code réel.
18. **Pourquoi `/health` et `/metrics` sont-ils silencieux ?** Les probes et scrapes ne doivent pas produire de bruit.
19. **Pourquoi `json.dumps` ?** Il sérialise les champs sans injection arbitraire dans le texte JSON.
20. **Pourquoi des probes Kubernetes ?** Readiness bloque le trafic avant prêt; liveness redémarre si malsain.
21. **Requests vs limits ?** Requests garantissent une capacité planifiée; limits plafonnent la consommation.
22. **Pourquoi deux réplicas ?** Disponibilité et répartition de la charge.
23. **Pourquoi pas `latest` seul ?** Il n'identifie pas précisément une révision reproductible.
24. **Pourquoi un tag SHA ?** Il permet de reprendre exactement l'image validée.
25. **Pourquoi l'utilisateur non-root ?** Réduit les droits si le conteneur est compromis.
