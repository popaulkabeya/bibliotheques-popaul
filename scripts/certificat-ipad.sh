#!/usr/bin/env bash
# certificat-ipad.sh — Certificats HTTPS de la Bibliothèque pour l'iPad (ou toute tablette).
#
# Safari n'active le hors-ligne (service worker, cache des livres) qu'en HTTPS.
# Ce script crée une petite autorité locale, une seule fois, puis un certificat
# serveur pour le nom Bonjour et l'adresse Wi-Fi actuels du Mac.
#
# L'autorité est restreinte (nameConstraints) aux noms en .local et aux adresses
# privées : même installée sur l'iPad, elle ne peut rien certifier sur Internet.
# Relancer le script après un changement d'adresse : seul le certificat serveur
# est refait, l'iPad n'a rien à réinstaller.
#
# Les clés restent hors du dépôt (public) et hors d'iCloud.
set -euo pipefail

DIR="${BIBLIO_TLS_DIR:-$HOME/Library/Application Support/Bibliotheque-Spirituelle/tls}"
HOTE="$(scutil --get LocalHostName | tr '[:upper:]' '[:lower:]').local"
IP="$(ipconfig getifaddr en0 || ipconfig getifaddr en1 || true)"
[ -n "$IP" ] || { echo "Pas d'adresse Wi-Fi : connectez le Mac au réseau puis relancez." >&2; exit 1; }

mkdir -p "$DIR"; chmod 700 "$DIR"; cd "$DIR"

if [ ! -f ca.key ]; then
  cat > ca.cnf <<'EOF'
[req]
distinguished_name = dn
prompt = no
x509_extensions = v3_ca
[dn]
CN = Bibliotheque Spirituelle - autorite locale
O = Bibliotheque Spirituelle
[v3_ca]
basicConstraints = critical, CA:TRUE, pathlen:0
keyUsage = critical, keyCertSign, cRLSign
subjectKeyIdentifier = hash
nameConstraints = critical, permitted;DNS:local, permitted;IP:192.168.0.0/255.255.0.0, permitted;IP:10.0.0.0/255.0.0.0, permitted;IP:172.16.0.0/255.240.0.0
EOF
  openssl genrsa -out ca.key 3072 2>/dev/null
  chmod 600 ca.key
  openssl req -x509 -new -key ca.key -sha256 -days 3650 -config ca.cnf -out ca.crt
  echo "Autorité locale créée : $DIR/ca.crt"
fi

cat > serveur.cnf <<EOF
[req]
distinguished_name = dn
prompt = no
[dn]
CN = $HOTE
[v3_srv]
basicConstraints = critical, CA:FALSE
keyUsage = critical, digitalSignature, keyEncipherment
extendedKeyUsage = serverAuth
subjectAltName = DNS:$HOTE, IP:$IP
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid,issuer
EOF
openssl genrsa -out serveur.key 2048 2>/dev/null
chmod 600 serveur.key
openssl req -new -key serveur.key -config serveur.cnf -out serveur.csr
# 820 jours : iOS refuse les certificats serveur de plus de 825 jours.
openssl x509 -req -in serveur.csr -CA ca.crt -CAkey ca.key -CAcreateserial -sha256 \
  -days 820 -extfile serveur.cnf -extensions v3_srv -out serveur.crt 2>/dev/null
rm -f serveur.csr

echo "Certificat serveur : $HOTE et $IP (valable 820 jours)"
echo "Relancez le serveur : launchctl kickstart -k gui/$(id -u)/com.popaul.bibliotheque-spirituelle"
