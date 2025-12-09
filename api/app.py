import os
import logging
from flask import Flask, jsonify, request
import psycopg2

# ----- Configuration à partir des variables d'environnement -----

API_PORT = int(os.getenv("API_PORT", "5000"))

DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "appdb")
DB_USER = os.getenv("DB_USER", "appuser")
DB_PASSWORD = os.getenv("DB_PASSWORD", "apppassword")

# ----- Initialisation de l'application Flask -----

app = Flask(__name__)

# ----- Configuration des logs -----

LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)  # le dossier logs/ doit exister
LOG_FILE = os.path.join(LOG_DIR, "api.log")

logger = logging.getLogger("api")
logger.setLevel(logging.INFO)

file_handler = logging.FileHandler(LOG_FILE)
formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


@app.after_request
def log_request(response):
    """Log basique de chaque requête HTTP."""
    logger.info("%s %s %s", request.method, request.path, response.status_code)
    return response


# ----- Fonction utilitaire pour la base de données -----

def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )


# ----- Endpoints de l'API -----

@app.route("/health", methods=["GET"])
def health():
    """Endpoint simple pour vérifier que l'API tourne."""
    return jsonify({"status": "ok"}), 200


@app.route("/visits", methods=["GET"])
def visits():
    """
    Endpoint de test de la base de données.
    - crée une table visits si elle n'existe pas
    - insère une ligne
    - renvoie le nombre total de visites
    """
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS visits (
                id SERIAL PRIMARY KEY,
                created_at TIMESTAMPTZ DEFAULT NOW()
            )
            """
        )

        cur.execute("INSERT INTO visits DEFAULT VALUES;")
        cur.execute("SELECT COUNT(*) FROM visits;")
        count = cur.fetchone()[0]

        conn.commit()
        cur.close()
        conn.close()

        return jsonify({"visits": count}), 200

    except Exception as e:
        logger.exception("Erreur lors de l'accès à la base de données")
        return jsonify({"error": "database error", "details": str(e)}), 500


# ----- Lancement de l'application -----

if __name__ == "__main__":
    # host=0.0.0.0 pour être accessible depuis d'autres conteneurs
    app.run(host="0.0.0.0", port=API_PORT)

