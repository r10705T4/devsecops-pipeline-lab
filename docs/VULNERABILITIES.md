# Vulnérabilités Intentionnelles - Archive Platform

Ce document catalogue de manière exhaustive les vulnérabilités de sécurité intentionnellement intégrées à l'application Archive Platform à des fins pédagogiques.

## 📊 Tableau Récapitulatif

| ID | Vulnérabilité | Sévérité | Catégorie | Localisation Principale |
|:---|:---|:---:|:---|:---|
| **V1** | Injection SQL | 🔴 CRITIQUE | SAST | `app.py`, Routes CRUD |
| **V2** | Cross-Site Scripting (XSS) | 🔴 CRITIQUE | SAST | Templates (Notes, Dossiers) |
| **V3** | Insecure Direct Object Reference (IDOR) | 🟠 ÉLEVÉ | SAST | Routes de suppression et édition |
| **V4** | Path Traversal | 🟡 MOYEN | SAST | Fonctions Upload/Download |
| **V5** | Hachage Faible (MD5) | 🟡 MOYEN | SAST | Authentification (`app.py`) |
| **V6** | Dépendances Obsolètes (CVE) | 🔴 CRITIQUE | SCA | `requirements.txt` |
| **V7** | Secrets Hardcodés | 🔴 CRITIQUE | Secrets | `app.py`, `config.py` |
| **V8** | Configuration Non Sécurisée | 🟡 MOYEN | Config | Mode Debug (`app.py`) |

---

## 🔴 Vulnérabilités SAST (Static Analysis)

### 1. Injection SQL (V1)
- **Sévérité** : 🔴 CRITIQUE
- **Description** : L'application construit des requêtes SQL par concaténation de chaînes de caractères sans utiliser de requêtes paramétrées.
- **Localisation** : 
    - Authentification : `login()` (l.64), `register()` (l.44)
    - Gestion Fichiers : `create_folder()` (l.106), `upload_file()` (l.142)
    - Recherche : `search()` (l.162)
    - **Nouveau (v2.0)** : `delete_file()`, `delete_folder()`, création/édition de notes, gestion des étiquettes.
- **Code Vulnérable** :
  ```python
  query = f"SELECT * FROM users WHERE username = '{username}'"
  ```
- **Impact** : Accès non autorisé, extraction de la base de données (Dump), contournement de l'authentification.
- **Correction** : Utiliser des placeholders `?` et passer les arguments via le curseur.

### 2. Cross-Site Scripting - XSS (V2)
- **Sévérité** : 🔴 CRITIQUE
- **Description** : Utilisation du filtre `|safe` dans Jinja2 et manque de validation sur les noms d'objets.
- **Localisation** : 
    - Affichage des notes (Titre et Contenu)
    - Nom des dossiers et des fichiers
    - Noms d'étiquettes
- **Code Vulnérable** :
  ```html
  <div class="note-content">{{ note[2]|safe }}</div>
  ```
- **Impact** : Vol de cookies de session, redirection malveillante, défaçage de l'interface.
- **Correction** : Supprimer `|safe` et implémenter une politique de sécurité du contenu (CSP).

### 3. Insecure Direct Object Reference - IDOR (V3)
- **Sévérité** : 🟠 ÉLEVÉ
- **Description** : Absence de vérification de la propriété d'un objet avant une action (suppression/édition).
- **Localisation** : 
    - `/delete_file/<id>`
    - `/delete_folder/<id>`
    - Édition des notes
- **Impact** : Un utilisateur peut supprimer ou modifier les fichiers de n'importe quel autre utilisateur en changeant simplement l'ID dans l'URL.
- **Correction** : Vérifier que `user_id` de l'objet correspond au `session['user_id']`.

### 4. Path Traversal (V4)
- **Sévérité** : 🟡 MOYEN
- **Description** : Le nom du fichier fourni par l'utilisateur est utilisé directement pour construire le chemin sur le serveur.
- **Localisation** : Fonctions `upload_file()` et `download_file()`.
- **Code Vulnérable** :
  ```python
  filename = file.filename # Pas de secure_filename()
  ```
- **Impact** : Lecture de fichiers sensibles (`/etc/passwd`, `.env`) ou écrasement de fichiers système.
- **Correction** : Utiliser `werkzeug.utils.secure_filename`.

### 5. Hachage Faible - MD5 (V5)
- **Sévérité** : 🟡 MOYEN
- **Description** : Les mots de passe sont stockés en utilisant l'algorithme MD5, considéré comme cassé.
- **Impact** : Déchiffrement rapide des mots de passe via des Rainbow Tables ou Force Brute.
- **Correction** : Utiliser `pbkdf2:sha256` ou `bcrypt`.

---

## 🔴 Vulnérabilités SCA (Components)

### 6. Dépendances Obsolètes (V6)
- **Sévérité** : 🔴 CRITIQUE
- **Description** : Utilisation de versions de bibliothèques avec des vulnérabilités connues (CVE).
- **Composants** : 
    - Flask 2.0.3, Werkzeug 2.0.3, Jinja2 3.0.3, Pillow 8.3.2, PyYAML 5.4.1.
- **Impact** : Exploitation de failles documentées dans le framework lui-même.
- **Correction** : Mettre à jour via `pip install --upgrade`.

---

## 🔴 Vulnérabilités Secrets & Config

### 7. Secrets Hardcodés (V7)
- **Sévérité** : 🔴 CRITIQUE
- **Description** : Présence de clés secrètes et tokens dans le code source.
- **Localisation** : `app.py` (secret_key), `config.py` (API_TOKEN, DATABASE_PASSWORD, STRIPE_KEY).
- **Impact** : Compromission totale si le code est exposé.
- **Correction** : Utiliser des variables d'environnement (`os.environ`).

### 8. Configuration Non Sécurisée (V8)
- **Sévérité** : 🟡 MOYEN
- **Description** : Le mode debug de Flask est activé.
- **Code Vulnérable** : `app.run(debug=True)`.
- **Impact** : Exposition de la stack trace et du terminal interactif en cas d'erreur.
- **Correction** : Désactiver le mode debug en environnement de test/prod.

---

## 🎯 Matrice de Traçabilité

| Fonctionnalité | Vulnérabilités Associées | Version Impactée |
|:---|:---|:---:|
| Authentification | V1 (SQLi), V5 (MD5), V7 (Secrets) | v1.0, v2.0 |
| Gestion Fichiers | V1 (SQLi), V2 (XSS), V3 (IDOR), V4 (Traversal) | v1.0, v2.0 |
| Notes (v2.0) | V1 (SQLi), V2 (XSS), V3 (IDOR) | v2.0 |
| Étiquettes (v2.0) | V1 (SQLi), V2 (XSS), V3 (IDOR) | v2.0 |
| Recherche | V1 (SQLi) | v1.0, v2.0 |
