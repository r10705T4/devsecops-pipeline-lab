# Avancement du projet

## État actuel des fonctionnalités

### Application Archive Platform

L'application Archive Platform est complète et fonctionnelle à 100%. Toutes les fonctionnalités prévues sont implémentées et testées. Le système d'authentification fonctionne correctement avec inscription et connexion. La gestion des fichiers permet l'upload, le download, et la suppression. L'organisation en dossiers et sous-dossiers est opérationnelle. Le système de tags et d'étiquettes est fonctionnel. La recherche de fichiers et dossiers est implémentée. L'interface utilisateur est adaptative avec support du thème sombre et clair.

### Pipeline CI/CD DevSecOps

La pipeline CI/CD est complète et fonctionnelle à 100%. Tous les composants sont implémentés et opérationnels :

**Infrastructure de base :**
- Structure du workflow GitHub Actions avec checkout du code
- Installation de Python 3.8 et des dépendances
- Configuration du caching pip pour optimisation
- Préparation de l'environnement avec virtual environment

**Tests de sécurité automatisés (tous opérationnels) :**
- ✅ SCA (Software Composition Analysis) avec Snyk - scan des dépendances Python
- ✅ Secret Detection avec Gitleaks - détection des secrets codés en dur
- ✅ SAST (Static Application Security Testing) avec Snyk Code - analyse du code source
- ✅ Container Analysis avec Snyk Container - scan de l'image Docker (format minimaliste, image locale)
- ✅ DAST (Dynamic Application Security Testing) avec OWASP ZAP Baseline - tests dynamiques

**Quality Gate et Orchestration :**
- ✅ Script gate_check.py centralisé : analyse tous les rapports JSON, applique la logique de décision (bloquer si > LOW), envoie notifications Slack consolidées
- ✅ Architecture à deux jobs : security_tests (exécution) et deploy_to_preprod (déploiement conditionnel)
- ✅ Outputs GitHub : can_deploy, critical_count, high_count, medium_count, low_count, total_count
- ✅ Upload d'artifacts : tous les rapports JSON sauvegardés pour traçabilité

**Notifications et Reporting :**
- ✅ Notifications Slack consolidées via webhook (un seul message complet avec résumé, recommandations, lien vers rapport)
- ✅ Format minimaliste : suppression du login GHCR, utilisation d'images locales uniquement

## Fonctionnalités complétées

### Version 2.1 - Rebranding et Documentation (Récent)
**Infrastructure et Identité :**
- Rebranding du projet en **DevSecOps Lab** pour mieux refléter son objectif pédagogique et technique.
- Centralisation et fiabilisation des scripts d'automatisation dans le répertoire `scripts/`.
- Mise à jour du script `fork_script.sh` pour supporter le nouveau nom du repository et améliorer la logique de fork/clonage.

**Documentation :**
- Création de `docs/WORKFLOW.md`, la documentation centrale décrivant le fonctionnement détaillé de la pipeline, les outils utilisés et les guides d'obtention des secrets.
- Restructuration du `README.md` avec l'ajout d'un sommaire et de liens directs vers les ressources techniques.

### Version 2.0 - Pipeline et Fonctionnalités Applicatives

**Application Archive Platform :**
Le système de suppression de fichiers et dossiers a été complété avec succès. Cette fonctionnalité inclut la suppression physique des fichiers du système de fichiers, la suppression en cascade des données associées dans la base de données, et les confirmations utilisateur avant exécution. Les vulnérabilités intentionnelles intégrées comprennent l'injection SQL et l'IDOR.

Le système de notes textuelles a été implémenté avec création, édition et suppression de notes, organisation des notes par dossier, et interface d'édition intuitive. Les vulnérabilités intentionnelles intégrées comprennent le XSS dans l'affichage avec |safe et l'injection SQL.

Le système d'étiquettes a été ajouté avec création d'étiquette avec nom et couleur personnalisée, attribution d'étiquettes multiples aux dossiers, et interface de gestion visuelle. Les vulnérabilités intentionnelles intégrées comprennent la validation insuffisante des entrées.

Le thème sombre/clair a été intégré avec basculement depuis la barre de navigation, sauvegarde de la préférence dans localStorage, et transitions animées entre les thèmes.

**Pipeline CI/CD DevSecOps :**
La pipeline a été complètement refactorisée avec les ajouts majeurs suivants :
- Création du script gate_check.py pour l'analyse centralisée des rapports et la logique de Quality Gate
- Fusion et simplification des workflows (suppression de test_zap_full_scan.yaml)
- Adoption du format minimaliste (suppression du login GHCR et du secret CR_PAT)
- Architecture à deux jobs avec déploiement conditionnel
- Système de notifications Slack consolidées
- Upload systématique de tous les rapports comme artifacts GitHub

## Problèmes connus et limitations

### Vulnérabilités non détectées

Certains types de vulnérabilités ne sont pas correctement détectés par les outils actuels. Le XSS stored via Jinja2 |safe est partiellement détecté par SAST mais peut nécessiter une confirmation manuelle. L'IDOR (Insecure Direct Object Reference) est difficile à détecter automatiquement et nécessite souvent une revue manuelle du code. La validation insuffisante des couleurs dans le système d'étiquettes n'est pas détectée car il s'agit d'une logique métier complexe.

### Limitations de la pipeline

La configuration utilise `continue-on-error: true` pour tous les tests de sécurité, ce qui permet à tous les scans de s'exécuter complètement et de générer des rapports détaillés. Cette approche est intentionnelle et optimale pour un projet éducatif, car elle garantit que toutes les vulnérabilités sont détectées et documentées. La décision finale de blocage est centralisée dans le script gate_check.py qui applique la logique métier : bloquer le déploiement uniquement si des vulnérabilités > LOW sont détectées (Critical, High, Medium) ou si des secrets sont trouvés par Gitleaks.

Le scan DAST avec OWASP ZAP utilise le scan baseline qui est rapide (5-10 minutes) mais moins exhaustif qu'un scan complet. Pour des analyses plus approfondies, un scan ZAP Full Scan pourrait être envisagé sur une base programmée (quotidienne ou hebdomadaire) sans impacter les temps de build des commits réguliers.

### Faux positifs

Les outils de sécurité génèrent occasionnellement des faux positifs qui nécessitent une investigation. La détection de secrets peut identifier des chaînes qui ressemblent à des secrets mais ne le sont pas. L'analyse SAST peut identifier des patterns qui ne sont pas réellement exploitables dans le contexte spécifique de l'application.

## Évolution des décisions

### Décisions validées

L'approche éducative de conservation des vulnérabilités a été validée. L'application ne sera pas corrigée et conservera ses vulnérabilités intentionnelles pour servir de cible de test permanente. Cette décision permet une démonstration continue et répétitive des capacités de la pipeline.

L'ordre des tests de sécurité a été validé. La séquence SCA → Secret Detection → SAST → Container Analysis → DAST a été choisie pour optimiser la détection précoce des problèmes les plus critiques et réduire le temps d'exécution global.

Le format minimaliste de la pipeline a été adopté. L'utilisation d'images Docker locales sans publication sur GitHub Container Registry simplifie l'architecture, réduit les dépendances (suppression du secret CR_PAT), et accélère les builds tout en maintenant la même qualité de tests de sécurité.

L'architecture à deux jobs avec Quality Gate centralisé a été validée. Le script gate_check.py fournit un point unique de décision pour le déploiement, envoie des notifications Slack consolidées informatives, et permet une séparation claire des responsabilités entre les tests et le déploiement.

Le système de notifications Slack consolidées a été préféré aux notifications à chaque étape. Cette approche évite la fatigue de notification tout en fournissant un rapport complet et actionnable à la fin de la pipeline.

### Qualité de la pipeline

Les indicateurs clés de performance sont maintenant stabilisés :
- **Temps d'exécution moyen** : 5 à 10 minutes pour l'ensemble de la pipeline (incluant les 5 types de tests + Quality Gate)
- **Taux de détection** : Élevé pour les vulnérabilités évidentes (SQL injection, XSS, secrets codés en dur, dépendances vulnérables), modéré pour les patterns complexes (IDOR, logique métier)
- **Fiabilité** : 100% des tests s'exécutent systématiquement grâce à continue-on-error, avec rapport complet généré à chaque run
- **Couverture** : 5 types de tests (SCA, Secrets, SAST, Container, DAST) couvrant l'ensemble de la stack applicative

### Couverture de sécurité

La couverture de sécurité est complète et satisfaisante :
- **Code applicatif** : ✅ Excellente (SAST détecte injection SQL, XSS, MD5, etc.)
- **Dépendances tierces** : ✅ Excellente (SCA avec Snyk détecte les CVE connus)
- **Secrets et configuration** : ✅ Bonne (Gitleaks détecte les secrets codés en dur)
- **Conteneurs** : ✅ Bonne (Snyk Container scanne l'image Docker)
- **Tests dynamiques** : ✅ Acceptable (ZAP Baseline détecte les vulnérabilités runtime)

**Points d'amélioration identifiés :**
- IDOR (Insecure Direct Object Reference) : Difficile à détecter automatiquement, nécessite des tests manuels complémentaires documentés dans SECURITY_TESTS.md
- Logique métier complexe : Validation des couleurs d'étiquettes, etc. non couverte par les outils automatisés
- ZAP Full Scan : Pourrait être ajouté comme workflow programmé (quotidien/hebdomadaire) pour des analyses plus approfondies sans impacter les builds réguliers

## Prochaines étapes

### Documentation des choix techniques
- Rédiger une documentation justifiant le choix de chaque outil (Snyk, Gitleaks, ZAP).
- Expliquer l'architecture à deux jobs et la logique du Quality Gate centralisé.

### Améliorations futures possibles
- Exploration de nouvelles fonctionnalités de sécurité (ex: Software Bill of Materials - SBOM).
- Intégration de scans programmés plus profonds.
- Analyse des retours utilisateurs pour affiner les guides et le script de fork.


