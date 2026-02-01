# Workflow DevSecOps - Pipeline de Sécurité CI/CD

Ce document décrit le workflow GitHub Actions qui constitue le cœur de ce projet DevSecOps. Il automatise la détection des vulnérabilités de sécurité à chaque modification du code.

**Sommaire**
1. [Vue d'ensemble](#vue-densemble)
2. [Les 5 Tests de Sécurité](#les-5-tests-de-sécurité)
3. [Quality Gate et Décision](#quality-gate-et-décision)
4. [Utilité pour un vrai projet](#utilité-pour-un-vrai-projet)
5. [Secrets requis](#secrets-requis)
6. [Comment reproduire le workflow](#comment-reproduire-le-workflow)
7. [Guides d'obtention des tokens](#guides-dobtention-des-tokens)
8. [Ressources complémentaires](#ressources-complémentaires)

---

## Vue d'ensemble

Le workflow **"Tests de sécurité DevSecOps"** s'exécute automatiquement à chaque push sur le repository ou sur demande manuelle (`workflow_dispatch`). Il orchestre 5 types de tests de sécurité séquentiels, analyse les résultats via un Quality Gate centralisé, et notifie les équipes via Slack.

**Architecture** : 2 jobs avec dépendance conditionnelle
- **Job 1** : `security_tests` - Exécution des tests et analyse des rapports
- **Job 2** : `deploy_to_preprod` - Déploiement conditionnel (uniquement si Quality Gate validé)

**Temps d'exécution** : ~5 à 10 minutes

---

## Les 5 Tests de Sécurité

Les tests s'exécutent dans l'ordre suivant avec l'option `continue-on-error: true` pour garantir que tous les scans produisent des rapports complets, même en cas d'échec individuel.

| Test | Outil | Cible | Objectif | Utilité dans un projet réel |
|------|-------|-------|----------|----------------------------|
| **SCA** (Software Composition Analysis) | Snyk | Fichier `requirements.txt` | Détecter les dépendances Python obsolètes ou vulnérables | Empêche l'utilisation de bibliothèques tierces compromises (ex: Log4Shell) |
| **Secret Detection** | Gitleaks | Historique Git et code source | Identifier les secrets codés en dur (clés API, tokens, mots de passe) | Évite les fuites d'identifiants critiques dans le repository |
| **SAST** (Static Application Security Testing) | Snyk Code | Code source Python | Analyser le code pour détecter les failles de programmation (injection SQL, XSS, etc.) | Corrige les vulnérabilités avant l'exécution, réduit les coûts de correction |
| **Container Security** | Snyk Container | Image Docker construite | Scanner l'OS de base et les packages système de l'image | Sécurise l'environnement d'exécution conteneurisé |
| **DAST** (Dynamic Application Security Testing) | OWASP ZAP | Application en cours d'exécution sur `localhost:5000` | Tester l'application runtime pour détecter les vulnérabilités dynamiques | Identifie les failles exploitables en situation réelle (configuration, sessions, etc.) |

---

## Quality Gate et Décision

Après l'exécution des 5 tests, le script `scripts/gate_check.py` analyse tous les rapports JSON générés et applique la logique métier suivante :

### Logique de décision

**Le déploiement est BLOQUÉ si :**
- Des vulnérabilités de sévérité **Critical**, **High** ou **Medium** sont détectées
- Des secrets sont trouvés par Gitleaks

**Le déploiement est AUTORISÉ si :**
- Seules des vulnérabilités **Low** sont présentes
- Aucun secret n'est détecté

### Notification Slack

Un message consolidé est envoyé à la fin du job `security_tests` contenant :
- Statut global (✅ autorisé / ⛔ bloqué)
- Résumé des vulnérabilités par sévérité (Critical/High/Medium/Low)
- Détails par type de test
- Recommandations priorisées
- Lien vers le rapport complet sur GitHub Actions

### Sorties (Outputs)

Le job expose les variables suivantes utilisées par le job de déploiement :
- `can_deploy` : Booléen indiquant si le déploiement est autorisé
- `critical_count`, `high_count`, `medium_count`, `low_count`, `total_count` : Nombre de vulnérabilités par sévérité

---

## Utilité pour un vrai projet

Ce workflow démontre les pratiques DevSecOps essentielles pour tout projet professionnel :

1. **Détection précoce** : Identifier les failles dès le développement, avant la production
2. **Couverture complète** : Analyse de la stack entière (dépendances, code, conteneurs, runtime)
3. **Automatisation** : Tests exécutés sans intervention manuelle à chaque commit
4. **Traçabilité** : Tous les rapports sauvegardés comme artifacts GitHub
5. **Réactivité** : Notifications instantanées sur Slack pour alerter l'équipe
6. **Contrôle qualité** : Quality Gate qui bloque les déploiements non sécurisés
7. **Conformité** : Répond aux standards de sécurité (OWASP, SOC2, ISO 27001)

---

## Secrets requis

Le workflow nécessite **2 secrets GitHub** configurés dans les paramètres du repository :

| Secret | Description | Utilisé par |
|--------|-------------|-------------|
| `SNYK_TOKEN` | Token d'authentification Snyk | SCA (Snyk), SAST (Snyk Code), Container (Snyk Container) |
| `SLACK_WEBHOOK_URL` | URL du webhook Slack pour les notifications | Script `gate_check.py` |

👉 **Cliquez ici pour naviguer vers les guides** expliquant comment obtenir ces informations : [Guides d'obtention des tokens](#guides-dobtention-des-tokens).

---

## Comment reproduire le workflow

### Prérequis

- **Système d'exploitation** : Linux
- **Compte GitHub** : Avec accès aux GitHub Actions
- **GitHub CLI** (`gh`) : Installé et authentifié
  - Guide d'installation recommandé : https://blog.stephane-robert.info/docs/pipeline-cicd/github/gh-cli/
- **Secrets** : Avoir obtenu un `SNYK_TOKEN` et un `SLACK_WEBHOOK_URL` valides (voir les [guides d'obtention des tokens](#guides-dobtention-des-tokens) pour plus de détails)

### Méthode 1 : Via le script automatisé (Recommandé)

Le script `scripts/fork_script.sh` automatise l'ensemble du processus :

```bash
chmod +x scripts/fork_script.sh
./scripts/fork_script.sh
```

**Ce que fait le script :**
1. Demande le nom du fork, le SNYK_TOKEN et le SLACK_WEBHOOK_URL
2. Récupère automatiquement votre nom d'utilisateur GitHub via `gh api`
3. Crée un fork du repository `r10705T4/devsecops-pipeline-lab` avec le nom spécifié
4. Configure les deux secrets (`SNYK_TOKEN` et `SLACK_WEBHOOK_URL`) dans le fork
5. Active les GitHub Actions sur le fork
6. Lance le workflow "Tests de sécurité DevSecOps"
7. Attend 5 secondes puis récupère l'ID du run
8. Affiche le suivi en temps réel avec `gh run watch`

**Résultat** : Le workflow s'exécute et vous recevez une notification Slack avec les résultats.

### Méthode 2 : Manuellement

1. **Forker le repository**
   - Rendez-vous sur https://github.com/r10705T4/devsecops-pipeline-lab
   - Cliquez sur "Fork" en haut à droite
   - Choisissez votre compte personnel comme destination

2. **Configurer les secrets**
   - Sur votre fork, allez dans **Settings** → **Secrets and variables** → **Actions**
   - Cliquez sur **New repository secret**
   - Ajoutez `SNYK_TOKEN` (voir guide ci-dessous)
   - Ajoutez `SLACK_WEBHOOK_URL` (voir guide ci-dessous)

3. **Activer GitHub Actions**
   - Allez dans l'onglet **Actions** de votre fork
   - Cliquez sur le bouton vert pour activer les workflows

4. **Lancer le workflow**
   - Dans l'onglet **Actions**, sélectionnez "Tests de sécurité DevSecOps"
   - Cliquez sur **Run workflow** → **Run workflow**
   - Suivez l'exécution en temps réel

---

## Guides d'obtention des tokens

### Guide 1 : Création de compte et obtention d'un token Snyk

Pour obtenir un token Snyk, vous devez d'abord avoir un compte sur la plateforme Snyk. Suivez les étapes ci-dessous :

1. Rendez-vous sur la page de connexion de Snyk : https://app.snyk.io/login
2. Une fois la page chargée, connectez-vous avec votre compte GitHub (recommandé) ou Google.
3. Une fois connecté, rendez-vous sur la page d'obtention du token : https://app.snyk.io/account
4. Une fois la page chargée, dans la section **"Auth token"** en dessous de l'en-tête **"KEY"**, cliquez sur **"Click to show"** pour afficher le token.
5. Copiez-le pour pouvoir accéder aux services de Snyk via la CLI dans les pipelines.

### Guide 2 : Obtention d'un webhook URL Slack

Ce webhook URL sera associé à un canal Slack où les notifications des tests de sécurité seront envoyées.

1. Si vous n'avez pas encore de compte Slack, créez-en un : https://slack.com/get-started#/createnew
2. Connectez-vous à votre compte Slack : https://slack.com/signin#/signin
3. Créez un nouvel espace de travail. C'est dans cet espace que vous créerez le canal de notifications.
4. Donnez un nom comme **"Automated security tests"** au nouvel espace de travail.
5. Cliquez sur **"Suivant"** ou ignorez les étapes suivantes jusqu'à la création de l'espace.
6. Si l'application vous demande si vous voulez continuer avec la version gratuite limitée, acceptez.
7. Une fois l'espace de travail créé, vous verrez plusieurs canaux par défaut. Ignorez-les et créez-en un nouveau nommé **"Security tests notifications"** avec la visibilité **"Public"**. Ignorez l'ajout d'autres personnes pour le moment.
8. Dès que vous avez créé l'espace et le canal, naviguez vers l'API Slack : https://api.slack.com/apps pour créer une application Slack.
9. Une fois la page chargée, suivez ces étapes pour créer la nouvelle app :
   - Cliquez sur le bouton **"Create New App"** (ou "Créer une nouvelle application")
   - Dans la modale, choisissez **"From scratch"**
   - Saisissez **"Send notif util"** dans le champ **"App name"**
   - Choisissez l'espace de travail créé précédemment (**"Automated security tests"**)
   - Validez
10. Dans l'interface de gestion de l'application, dans la barre latérale gauche, section **"Features"**, choisissez **"Incoming Webhooks"**.
11. Activez la fonctionnalité **"Incoming Webhook"** en cliquant sur le bouton pour passer de **"Off"** à **"On"**.
12. Une fois activé, défilez vers le bas et cliquez sur le bouton **"Add New Webhook"**.
13. Dans l'interface qui s'affiche, choisissez le canal **"Security tests notifications"** dans le champ dédié. Si vous ne le voyez pas, commencez à le saisir et il apparaîtra.
14. Cliquez sur le bouton **"Autoriser"** (ou "Allow") pour créer le nouveau webhook URL.
15. Une fois la page rechargée, défilez vers le bas. Vous verrez le nouveau webhook URL créé.
16. **Copiez le webhook URL** (il ressemble à : `https://hooks.slack.com/services/T.../B.../...`)
17. (Optionnel) Testez le webhook : Ouvrez un terminal et exécutez :
    ```bash
    export SLACK_WEBHOOK_URL="https://hooks.slack.com/services/..."
    curl -X POST -H 'Content-type: application/json' \
      --data '{"text":"Init..."}' \
      $SLACK_WEBHOOK_URL
    ```
18. Vérifiez dans le canal Slack que le message "Init..." apparaît. Félicitations, votre webhook est fonctionnel !

---

## Ressources complémentaires

- [Documentation GitHub Actions](https://docs.github.com/en/actions)
- [Documentation Snyk](https://docs.snyk.io/)
- [Documentation OWASP ZAP](https://www.zaproxy.org/docs/)
- [Documentation Gitleaks](https://github.com/gitleaks/gitleaks)
