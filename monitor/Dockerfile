# Image de base légère avec Python
FROM python:3.11-alpine

# Création d'un utilisateur non-root (bonne pratique, même si non imposé)
RUN addgroup -S app && adduser -S app -G app

# Répertoire de travail
WORKDIR /app

# Copie du script de monitoring
COPY monitor.py .

# On passe à l'utilisateur non-root
USER app

# Variables d'environnement par défaut
ENV LOG_FILE=/logs/api.log
ENV INTERVAL=5

# Commande de démarrage
CMD ["python", "-u", "monitor.py"]
