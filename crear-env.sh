#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if [[ -e .env ]]; then
  echo 'Ya existe .env. Se conservaron sus credenciales.'
  exit 0
fi
postgres=$(openssl rand -hex 16)
pgadmin=$(openssl rand -hex 16)
jupyter=$(openssl rand -hex 24)
umask 077
set -o noclobber
sed -e "s/^POSTGRES_PASSWORD=$/POSTGRES_PASSWORD=$postgres/" \
    -e "s/^PGADMIN_PASSWORD=$/PGADMIN_PASSWORD=$pgadmin/" \
    -e "s/^JUPYTER_TOKEN=$/JUPYTER_TOKEN=$jupyter/" .env.example > .env
echo 'Archivo .env creado.'
