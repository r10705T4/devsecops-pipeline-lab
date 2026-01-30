FROM python:3.8-slim

WORKDIR /app

# Installer les dépendances
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code source
COPY . .

# Créer le dossier uploads
RUN mkdir -p uploads

# Initialiser la base de données
RUN python init_db.py

# Exposer le port
EXPOSE 5000

# Commande de lancement
CMD ["python", "app.py"]
