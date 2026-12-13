# Self-hosted setup

Projectopdracht DevOps, AP Hogeschool. Self-hosted omgeving met Docker Compose.

Publiek bereikbaar via Tailscale Funnel: https://abdessamad.tail6d35c4.ts.net/

## Opstarten

1. Kopieer `.env.example` naar `.env` en vul de waarden in
2. Kopieer `authelia/users_database.example.yml` naar `authelia/users_database.yml` en zet je wachtwoord-hash erin
3. Start alles:

       docker compose up -d

## Diensten

| Pad | Dienst | Inloggen nodig |
|---|---|---|
| / | infopagina (nginx): uitleg en schema van de setup | nee, publiek |
| /authelia | loginpagina (Authelia) | - |
| /bookstack | BookStack: wiki voor mijn cursusnotities (database MariaDB op intern netwerk) | ja |
| /schaak | Schaakapp (eigen app): mijn Chess.com ratings en laatste partijen | ja |
| /vaultwarden | Vaultwarden: mijn eigen wachtwoordmanager (werkt met de Bitwarden-apps) | eigen login |
| /jupyter | JupyterLab: Python-notebooks voor mijn AI-oefeningen | ja |
| /grafana | Grafana: dashboard met verkeer en fouten per dienst (data van Prometheus, intern) | ja |

## Backups

Een container `backup` maakt 10 minuten na het opstarten en daarna elke 24 uur een backup met **Restic**:

- **Wat:** een dump van de BookStack-database en de gegevens van Authelia, BookStack, Vaultwarden, JupyterLab en Grafana
- **Waar:** lokaal in `backups/restic`, en extern als `EXTERNE_REPO` ingevuld is in `.env`
- **Versleuteld:** met `RESTIC_PASSWORD` uit `.env`
- **Hoe lang:** 7 dagelijkse, 4 wekelijkse en 3 maandelijkse backups

Prometheus wordt niet gebackupt: dat zijn enkel metingen die opnieuw verzameld worden.

Nu meteen een backup maken:

    docker compose run --rm backup nu

Backups bekijken:

    docker compose run --rm --entrypoint restic backup -r /repo-lokaal snapshots

### Terugzetten (getest)

1. Laatste backup terugzetten naar de map `restore`:

       docker compose run --rm --entrypoint restic backup -r /repo-lokaal restore latest --target /restore

2. De BookStack-database terugzetten uit de dump (via de backup-container, die mariadb-client heeft):

       docker compose run --rm --entrypoint sh backup -c 'MYSQL_PWD=$BOOKSTACK_DB_ROOT_PASSWORD mariadb --skip-ssl -h bookstack-db -u root bookstack < /restore/dumps/bookstack.sql'

## Automatisch uitrollen (CI/CD)

Bij elke push naar `main` start de workflow `.github/workflows/deploy.yml`:

1. **testen** (in de cloud van GitHub): voert de tests van de schaakapp uit
2. **bouwen** (in de cloud van GitHub): bouwt het image van de schaakapp en pusht het naar `ghcr.io`, met de commit-hash als tag
3. **uitrollen** (op mijn laptop, via een self-hosted runner): `git pull`, zet de commit-hash als `SCHAAKAPP_TAG` in `.env`, en doet `docker compose pull` en `docker compose up -d`

De actions zijn vastgepind op een commit-hash.

## Documentatie

Zie `DOCUMENTATIE.md`, of online op de infopagina (`/`).
