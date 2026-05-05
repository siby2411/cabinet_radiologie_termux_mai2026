#!/bin/bash
LOG_DIR="/root/logs_apps"
mkdir -p $LOG_DIR

echo "🧹 Nettoyage des processus et des anciens logs..."
pkill -9 python3
pkill -9 cloudflared
rm -f $LOG_DIR/*.log
sleep 3

# Fonction de lancement avec le binaire python interne au venv
launch_app() {
    local path=$1; local port=$2; local name=$3
    if [ -d "$path" ]; then
        echo "🚀 Démarrage de $name..."
        cd "$path"
        # On utilise le chemin direct vers python pour éviter tout conflit de PATH
        nohup ./venv/bin/python manage.py runserver 0.0.0.0:$port --noreload > "$LOG_DIR/$name.log" 2>&1 &
        sleep 3
        # Tunnel Cloudflare forcé en IPv4 (127.0.0.1)
        nohup cloudflared tunnel --url http://127.0.0.1:$port > "$LOG_DIR/tunnel_$name.log" 2>&1 &
        echo "   [OK] $name est en cours de lancement."
    else
        echo "   [ERREUR] Dossier $path introuvable."
    fi
}

# --- LANCEMENT DES 4 SERVICES ---
launch_app "/root/analyse_medicale" 5003 "analyses"
launch_app "/root/cabinet_radiologie" 5004 "radiologie"
launch_app "/root/clinique_dentaire" 5005 "dentaire"
launch_app "/root/shared/htdocs/scanner2026" 8000 "scanner"

echo -e "\n⏳ Génération des liens Internet (Attente de 20s)..."
sleep 20

echo -e "\n===================================================="
echo -e "🔗 VOS APPLICATIONS OMEGA SONT EN LIGNE :"
echo -e "===================================================="
grep -o 'https://[-a-z0-9.]*\.trycloudflare.com' $LOG_DIR/tunnel_*.log | uniq
echo "===================================================="
