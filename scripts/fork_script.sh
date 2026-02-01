#!/bin/bash

# 1. Collecte des informations
read -p "Saisissez le nom du fork (ex: mon-projet-sec) : " NEW_REPO_NAME
read -p "Entrez votre Snyk Token : " SNYK_TOKEN
read -p "Entrez votre Slack Webhook URL : " SLACK_WEBHOOK_URL

# Récupération dynamique du nom d'utilisateur GitHub
GITHUB_USERNAME=$(gh api user --jq .login)
FULL_REPO_NAME="$GITHUB_USERNAME/$NEW_REPO_NAME"

echo "--- Création du fork : $FULL_REPO_NAME ---"

# 2. Fork
# On utilise --clone=false pour effectuer un fork distant uniquement, sans téléchargement local du code
gh repo fork r10705T4/devsecops-pipeline-lab --fork-name "$NEW_REPO_NAME" --clone=false

# 3. Configuration des Secrets
echo "Configuration des secrets..."
gh secret set SNYK_TOKEN --body "$SNYK_TOKEN" -R $FULL_REPO_NAME
gh secret set SLACK_WEBHOOK_URL --body "$SLACK_WEBHOOK_URL" -R $FULL_REPO_NAME

# 4. Activation et exécution du Workflow
# Utilisation du nom de fichier .yaml pour éviter les erreurs de caractères spéciaux
WORKFLOW_FILE="Tests de sécurité DevSecOps"

echo "Activation du workflow..."
gh api -X PUT "/repos/$FULL_REPO_NAME/actions/permissions" -F "enabled=true"

echo "Lancement du scan de sécurité..."
gh workflow run "$WORKFLOW_FILE" -R $FULL_REPO_NAME

# 5. Suivi de l'exécution
echo "Attente du démarrage du run..."
sleep 5
RUN_ID=$(gh run list --workflow="$WORKFLOW_FILE" --limit 1 --json databaseId --jq '.[0].databaseId' -R $FULL_REPO_NAME)

if [ "$RUN_ID" != "null" ] && [ -n "$RUN_ID" ]; then
    echo "Suivi du Run ID : $RUN_ID"
    gh run watch "$RUN_ID" -R $FULL_REPO_NAME
else
    echo "Erreur : Impossible de trouver un run actif. Vérifiez l'onglet Actions sur GitHub."
fi

echo "--- Processus terminé ---"
echo "Vérifiez vos notifications Slack."
