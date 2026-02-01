# Architecture et patterns du système

## Architecture générale

Le système est un laboratoire DevSecOps composé de deux parties principales interconnectées. La première partie est l'application Archive Platform elle-même, une application web Flask déployée dans un conteneur Docker. La seconde partie est la pipeline CI/CD DevSecOps Lab, un workflow GitHub Actions qui s'exécute à chaque modification du code source.

L'application suit une architecture MVC classique avec Flask comme contrôleur, SQLite comme stockage de données, et templates Jinja2 comme vue. Cette architecture simple est délibérément choisie pour faciliter la compréhension du code et l'identification des vulnérabilités. Le déploiement utilise Docker pour créer un conteneur reproductible et isoler l'environnement d'exécution.

## Architecture de la pipeline CI/CD

La pipeline CI/CD adopte une architecture moderne à deux jobs interconnectés avec dépendances et partage de données via outputs.

Le premier job, security_tests, est organisé en plusieurs étapes séquentielles :
1. Préparation de l'environnement (checkout, Python, cache, dépendances)
2. Analyse SCA (Software Composition Analysis) avec Snyk
3. Détection de secrets avec Gitleaks
4. Analyse SAST (Static Application Security Testing) avec Snyk Code
5. Analyse du conteneur Docker avec Snyk Container (format minimaliste, image locale)
6. DAST (Dynamic Application Security Testing) avec OWASP ZAP Baseline
7. Quality Gate & Notification : Le script gate_check.py analyse tous les rapports JSON, applique la logique de décision (bloquer si vulnérabilités > LOW), envoie une notification Slack consolidée avec résumé complet et recommandations, et définit les outputs can_deploy, critical_count, high_count, medium_count, low_count, total_count.

Le deuxième job, deploy_to_preprod, dépend du premier (needs: security_tests) et s'exécute conditionnellement (if: needs.security_tests.outputs.can_deploy == 'true'). Ce job représente le déploiement en pré-production et ne s'exécute que si le Quality Gate est validé, c'est-à-dire uniquement en présence de vulnérabilités LOW ou aucune vulnérabilité.

## Patterns de sécurité détectés

L'application contient plusieurs patterns de vulnérabilités récurrents qui sont systématiquement détectés par les outils de la pipeline.

Le premier pattern est l'injection SQL non paramétrée, présent dans toutes les requêtes SQL de l'application. Les requêtes sont construites par concaténation de chaînes de caractères, permettant à un attaquant d'injecter du code SQL arbitraire. Ce pattern est détecté par l'analyse SAST et peut être exploité via les formulaires de connexion, de recherche, et de création de contenus.

Le deuxième pattern est le XSS via le filtre Jinja2 |safe, qui désactive l'échappement automatique du HTML. Ce pattern est particulièrement dangereux car il permet l'exécution de scripts malveillants dans le navigateur des utilisateurs. Il est partiellement détecté par l'analyse SAST et confirmé par le DAST.

Le troisième pattern est la manipulation de chemins de fichiers sans validation, permettant le path traversal. Ce pattern est exploitable lors de l'upload et du download de fichiers et est détecté par l'analyse SAST.

Le quatrième pattern est le stockage de mots de passe avec MD5 sans salage, ce qui les rend vulnérables aux attaques par rainbow tables. Ce pattern est détecté par l'analyse SAST.

Le cinquième pattern est les secrets codés en dur dans app.py et config.py, incluant des clés secrètes, des tokens API, et des mots de passe de base de données. Ce pattern est détecté par la détection de secrets.

## Relations entre composants

La pipeline CI/CD est conçue pour être modulaire et extensible. Chaque test est encapsulé dans une étape distincte avec ses propres dépendances et sorties. Les résultats de chaque test sont enregistrés dans des fichiers JSON distincts, permettant une analyse ultérieure et une traçabilité complète.

Les notifications Slack sont envoyées de manière consolidée à la fin du job security_tests via le script gate_check.py. Cette approche évite la fatigue de notification en envoyant un seul message complet contenant : le statut global (✅ autorisé / ⛔ bloqué), le résumé des vulnérabilités par sévérité (Critical/High/Medium/Low), les détails par type de test (SAST, SCA, Container, DAST), les recommandations priorisées, et un lien vers le rapport complet sur GitHub Actions. Cette notification unique est plus informative et moins intrusive que des notifications à chaque étape.

