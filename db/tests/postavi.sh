#!/bin/sh
# Diže prazan lokalni Postgres na /tmp/pg:5433 i primjenjuje migracije.
set -e
K=$(cd "$(dirname "$0")/.." && pwd); B=$(ls -d /usr/lib/postgresql/*/bin | tail -1); D=/tmp/pg
S="su postgres -s /bin/sh -c"; $S "$B/pg_ctl -D $D/data stop -m immediate" >/dev/null 2>&1 || true
rm -rf $D; mkdir $D; chown postgres $D
$S "$B/initdb -D $D/data -A trust -E UTF8 --locale=C.UTF-8 >/dev/null && $B/pg_ctl -D $D/data -o '-k $D -p 5433 -h \"\"' -l $D/log -w start >/dev/null"
P="psql -q -v ON_ERROR_STOP=1 -h $D -p 5433 -U postgres"; $P -c 'create database mreza'
for f in "$K"/migrations/*.sql "$K/seed.sql"; do $P -d mreza -f "$f"; done; echo "baza spremna"
