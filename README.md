# DevSecOps Lab - Archive Platform Pipeline

![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-green.svg)
![Flask](https://img.shields.io/badge/flask-2.0.3-red.svg)
![Licence](https://img.shields.io/badge/licence-Éducatif-yellow.svg)

⚠️ **ATTENTION: Cette application contient VOLONTAIREMENT des vulnérabilités de sécurité à des fins éducatives. NE PAS utiliser en production.**

**Sommaire**
1. [Description](#description)
2. [Objectif](#objectif)
3. [Stack technologique](#stack-technologique)
4. [Exécution en local](#exécution-en-local)
5. [Structure du projet](#structure-du-projet)
6. [Documentation Technique](#documentation-technique)
7. [Fonctionnalités interface](#fonctionnalités-interface)
8. [Avertissements Importants](#avertissements-importants)
9. [Ressources Complémentaires](#ressources-complémentaires)

## 📋 Description

Archive Platform est une application web servant de support à une pipeline DevSecOps complète sur GitHub Actions. Elle permet de démontrer l'intégration séquentielle d'outils de sécurité automatisés comme Snyk et Gitleaks. Le projet valide ainsi la capacité à détecter des failles en continu.

## 🎯 Objectif

L'objectif principal est de sécuriser le cycle de développement par une détection précoce des vulnérabilités via une pipeline DevSecOps complète. Consultez la documentation du [workflow](docs/WORKFLOW.md) pour les détails techniques sur les tests, leur configuration et leur reproduction.

## ⚙️ Stack technologique

L'application repose sur des technologies modernes et légères pour faciliter l'analyse :

- **Frontend** : Interface développée en HTML5, CSS3 et JavaScript vanilla pour une performance optimale.
- **Backend** : Framework Flask (Python 3.8+) assurant la gestion des routes et de la logique métier.
- **Templates** : Utilisation du moteur de rendu Jinja2 pour la génération dynamique des pages.
- **Base de données** : SQLite pour un stockage local simple, portable et efficace.

## 🚀 Exécution en local

### Prérequis

- Docker
- Docker compose

### Étapes à suivre

1. **Cloner ou télécharger le projet**

```bash
cd devsecops-pipeline-lab/
```
2. **Créer le database.db pour la base de données sqlite utilisée par l'application**

```bash
cp database.db.seeding
```

3. **Configurez le port d'exécution de l'application**

```bash
# Créez le fichier .env
cp .env.example .env

# Ouvrez le fichier .env et modifiez le port défini si  la valeur par défaut ne vous convient pas
# Sinon ne modifiez rien
```

4. **Lancer l'application**

```bash
python init_db.py
```

5. **Accéder à l'application**
   - **Interface principale**: http://localhost:5000
   - **Documentation vulnérabilités**: http://localhost:5000/vulnerabilities

### Compte de Test

- **Nom d'utilisateur**: `admin`
- **Mot de passe**: `test123`

## 📁 Structure du projet

```
devsecops-pipeline-lab/
├── app.py                  # 🐍 Serveur Flask principal
├── config.py               # ⚙️ Configuration (avec secrets exposés)
├── requirements.txt        # 📦 Dépendances (versions vulnérables)
├── init_db.py             # 🗃️ Initialisation base de données
├── README.md              # 📖 Cette documentation
├── database.db            # 💾 Base SQLite (créée automatiquement)
├── templates/             # 🎨 Templates HTML
│   ├── base.html          # Template de base
│   ├── index.html         # Page d'accueil
│   ├── login.html         # Connexion
│   ├── register.html      # Inscription
│   ├── dashboard.html     # Interface principale
│   └── vulnerabilities.html # Documentation sécurité
├── static/                # 🎨 Ressources statiques
│   ├── css/
│   │   ├── style.css      # Styles principaux
│   │   └── vulnerabilities.css # Styles documentation
│   ├── js/
│   │   └── app.js         # JavaScript interactif
│   └── images/            # Images (vide initialement)
└── uploads/               # 📁 Fichiers uploadés (vide initialement)
```

## 📚 Documentation Technique

Cette documentation complète couvre tous les aspects du projet :

- 🔄 **[Workflow DevSecOps](docs/WORKFLOW.md)** - Pipeline CI/CD complète : tests de sécurité (SCA, SAST, DAST, etc.), Quality Gate, configuration des secrets et reproduction.
- 🔐 **[Vulnérabilités Détaillées](docs/VULNERABILITIES.md)** - Catalogue exhaustif des 8 vulnérabilités intentionnelles avec exemples de code et recommandations.
- 🧪 **[Tests de Sécurité](docs/SECURITY_TESTS.md)** - Guide pratique d'exploitation et de validation avec commandes et scripts.

## 🎨 Fonctionnalités interface

### Design Moderne

- **Style**: Interface professionnelle similaire à Google Drive
- **Couleurs**: Palette neutre avec accents bleus/verts
- **Typographie**: Font Inter pour une lisibilité optimale
- **Responsive**: Adaptation automatique à tous les écrans
- **Icônes**: Font Awesome 6 pour une iconographie cohérente

### Fonctionnalités UX

| Description | Détails |
| :--- | :--- |
| Authentification | Système complet d'inscription et de connexion utilisateur. |
| Gestion de fichiers | Upload par glisser-déposer, téléchargement et organisation. |
| Organisation | Création de dossiers et navigation hiérarchique. |
| Recherche | Moteur de recherche de fichiers et dossiers en temps réel. |
| Suppression (v2.0) | Suppression physique des fichiers et suppression en cascade (données liées). |
| Notes (v2.0) | Création, édition et organisation de notes textuelles au sein des dossiers. |
| Étiquettes (v2.0) | Organisation visuelle des dossiers via des étiquettes colorées personnalisables. |
| Thème (v2.0) | Basculement fluide entre mode sombre et mode clair avec sauvegarde des préférences. |

## 🚨 Avertissements Importants

1. **⛔ Usage Éducatif Uniquement**: Cette application ne doit JAMAIS être utilisée en production
2. **🔒 Environnement Isolé**: Utiliser uniquement dans un environnement de test sécurisé
3. **🚫 Données Sensibles**: Ne jamais utiliser de vraies données personnelles
4. **⚖️ Responsabilité**: L'utilisateur est responsable de l'usage qu'il fait de cette application
5. **🌐 Réseau Local**: Utiliser uniquement sur localhost ou réseau isolé

## 📚 Ressources Complémentaires

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Flask Security Guide](https://flask.palletsprojects.com/en/2.0.x/security/)
- [CVE Database](https://cve.mitre.org/)
- [SANS Secure Coding](https://www.sans.org/white-papers/2172/)
- [Python Security](https://python-security.readthedocs.io/)
