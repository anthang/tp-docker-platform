# Architecture de la mini-plateforme Docker

## Contexte
Cette plateforme est une mini-application web composée de plusieurs services conteneurisés :
- une API (backend) qui expose des endpoints HTTP,
- une base de données PostgreSQL pour stocker des données,
- un reverse proxy NGINX qui sert de point d'entrée depuis l'extérieur,
- un service de monitoring qui analyse les logs de l'API.

L'objectif est de tout faire fonctionner uniquement avec Docker et Docker Compose, sans rien installer directement sur la VM.

## Services
- api :
  - API écrite en Python (par exemple Flask).
  - Tourne dans son propre conteneur.
  - Se connecte à la base de données PostgreSQL.
  - Écrit ses logs dans un fichier `logs/api.log` monté via un volume.
  - N'est pas exposée directement à l'hôte, seulement via le reverse proxy.

- db :
  - Base de données PostgreSQL officielle (image Docker Hub).
  - Stocke ses données dans un volume nommé pour être persistante.
  - Accessible uniquement depuis le réseau Docker backend.
  - Non accessible directement depuis la machine hôte.

- reverse :
  - Reverse proxy basé sur NGINX.
  - Écoute sur le port 80 dans le conteneur.
  - Exposé sur le port 8080 sur la machine hôte.
  - Redirige les requêtes `/api` vers le service `api`.

- monitor :
  - Conteneur léger (script Python par exemple).
  - Lit périodiquement le fichier de logs de l'API (`logs/api.log`) via un volume partagé.
  - Affiche des statistiques simples (nombre de requêtes, erreurs HTTP, etc.).
  - N'appelle jamais directement l'API, il ne fait que lire les logs.

## Réseaux
- frontend :
  - Réseau reliant le reverse proxy (`reverse`) et l'API (`api`).
  - C'est le réseau "exposé" vers l'extérieur via le reverse proxy.
  - La base de données n'est pas connectée à ce réseau.

- backend :
  - Réseau interne reliant l'API (`api`) et la base de données (`db`).
  - Utilisé pour que l'API parle à la DB via le nom de service (ex: `db`).
  - Le reverse proxy n'est pas connecté à ce réseau.

## Volumes
- db-data :
  - Volume nommé monté sur `/var/lib/postgresql/data` dans le conteneur `db`.
  - Permet de garder les données même si le conteneur est supprimé.

- api-logs :
  - Volume partagé monté dans :
    - l'API (par exemple `/app/logs`),
    - le reverse proxy (si besoin d'accès aux logs),
    - le monitor.
  - Contient le fichier `api.log` généré par l'API.

## Ports exposés
- Port 8080 (hôte) → port 80 (conteneur `reverse`).
  - Permet d'accéder à l'application depuis le navigateur via `http://localhost:8080`.
- La base de données `db` n'expose aucun port sur l'hôte.
- L'API `api` n'expose aucun port sur l'hôte, seulement internement via les réseaux Docker.

## Contraintes importantes
- L’API doit contacter la base de données en utilisant le nom de service (par ex. `db`) et non une adresse IP.
- La base de données ne doit pas être accessible depuis la machine hôte (pas de publication de port).
- Le reverse proxy doit être exposé sur le port 8080 côté hôte.
- Les données de la base de données doivent être persistantes grâce au volume `db-data`.
- Les logs de l'API doivent être stockés dans un volume partagé `api-logs` et être accessibles au conteneur `monitor`.
- Le conteneur `monitor` n'a pas le droit d'appeler directement l'API, seulement de lire les logs.
- L'utilisateur à l'intérieur du conteneur de l'API ne doit pas être root.
- Le système de fichiers de l'API doit être en lecture seule, sauf pour le répertoire `logs/`.
- Le port utilisé par l'API doit être configurable via une variable d'environnement.

