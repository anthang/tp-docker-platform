import time
import os
from collections import Counter

LOG_FILE = os.getenv("LOG_FILE", "/logs/api.log")
INTERVAL = int(os.getenv("INTERVAL", "5"))  # secondes

def parse_status_from_line(line: str) -> str | None:
    """
    Extrait le code HTTP depuis une ligne de log.
    Exemple de ligne :
    2025-12-08 12:44:01,779 INFO GET /health 200
    """
    parts = line.strip().split()
    if len(parts) < 6:
        return None
    # parts[3] = METHOD, parts[4] = PATH, parts[5] = STATUS
    status = parts[5]
    return status

def compute_stats():
    if not os.path.exists(LOG_FILE):
        print(f"[monitor] Fichier de logs introuvable : {LOG_FILE}")
        return

    try:
        with open(LOG_FILE, "r") as f:
            lines = f.readlines()
    except Exception as e:
        print(f"[monitor] Erreur de lecture du fichier de logs : {e}")
        return

    total = 0
    status_codes = Counter()

    for line in lines:
        status = parse_status_from_line(line)
        if status is None:
            continue
        total += 1
        status_codes[status] += 1

    # Regrouper par grandes familles (2xx, 4xx, 5xx)
    families = Counter()
    for code, count in status_codes.items():
        if code.startswith("2"):
            families["2xx"] += count
        elif code.startswith("4"):
            families["4xx"] += count
        elif code.startswith("5"):
            families["5xx"] += count
        else:
            families["other"] += count

    print("----- [monitor] Statistiques des requêtes -----")
    print(f"Total requêtes : {total}")
    print(f"2xx : {families['2xx']}")
    print(f"4xx : {families['4xx']}")
    print(f"5xx : {families['5xx']}")
    if families["other"] > 0:
        print(f"Autres : {families['other']}")
    print("-----------------------------------------------")

def main():
    print(f"[monitor] Démarrage, lecture de {LOG_FILE} toutes les {INTERVAL} secondes.")
    while True:
        compute_stats()
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()

