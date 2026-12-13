#!/bin/sh
# Backupscript: dump van de database + Restic-backup van de volumes.
# Gebruik:  (geen argument) = elke 24 uur een backup   |   "nu" = één backup en stoppen
set -e

# Altijd een lokale kopie, en een externe als EXTERNE_REPO ingevuld is in .env
REPOS="/repo-lokaal"
[ -n "$EXTERNE_REPO" ] && REPOS="$REPOS $EXTERNE_REPO"

doe_backup() {
  echo "== Backup gestart: $(date)"

  # 1. Dump van de BookStack-database (een kopie van de databasebestanden zelf kan half geschreven zijn)
  mkdir -p /dumps
  MYSQL_PWD="$BOOKSTACK_DB_ROOT_PASSWORD" mariadb-dump --skip-ssl -h bookstack-db -u root \
    --single-transaction bookstack > /dumps/bookstack.sql
  echo "Database-dump gemaakt: $(du -h /dumps/bookstack.sql | cut -f1)"

  # 2. Restic: versleutelde backup naar elke repository
  for repo in $REPOS; do
    echo "-- Repository: $repo"
    restic -r "$repo" cat config >/dev/null 2>&1 || restic -r "$repo" init
    restic -r "$repo" backup /dumps /data --tag dagelijks --host selfhosted
    # oude backups opruimen: 7 dagelijkse, 4 wekelijkse, 3 maandelijkse bijhouden
    restic -r "$repo" forget --group-by tags --keep-daily 7 --keep-weekly 4 --keep-monthly 3 --prune
  done

  echo "== Backup klaar: $(date)"
}

if [ "$1" = "nu" ]; then
  doe_backup
  exit 0
fi

# eerst 10 minuten wachten, zodat deze container niet tegelijk start
# met een backup die je met de hand doet (twee keer tegelijk = kapotte repository)
sleep 600

while true; do
  doe_backup || echo "!! Backup mislukt: $(date)"
  sleep 86400   # 24 uur wachten
done
