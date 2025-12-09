# Image de base légère avec Python
FROM python:3.11-alpine

# Installation des dépendances système nécessaires pour psycopg2
RUN apk add --no-cache gcc musl-dev postgresql-dev curl

# Création d'un utilisateur non-root
RUN addgroup -S app && adduser -S app -G app

# Répertoire de travail
WORKDIR /app

# Copie des dépendances Python
COPY requirements.txt .

# Installation des dépendances Python
RUN pip install --no-cache-dir -r requirements.txt

# Copie du code de l'application
COPY . .

# Création du répertoire de logs et attribution des droits
RUN mkdir -p logs && chown -R app:app /app

# On passe à l'utilisateur non-root
USER app

# Variable d'environnement pour le port de l'API (par défaut 5000)
ENV API_PORT=5000

# Port exposé côté conteneur (interne)
EXPOSE 5000

# Commande de démarrage de l'application
CMD ["python", "app.py"]
