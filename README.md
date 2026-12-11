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
| /authelia | loginpagina (Authelia) | - |
| /whoami | testdienst | ja |
| /bookstack | BookStack: wiki voor mijn cursusnotities (database MariaDB op intern netwerk) | ja |
| /schaak | Schaakapp (eigen app): mijn Chess.com ratings en laatste partijen | ja |
| /vaultwarden | Vaultwarden: mijn eigen wachtwoordmanager (werkt met de Bitwarden-apps) | eigen login |
| /jupyter | JupyterLab: Python-notebooks voor mijn AI-oefeningen | ja |
| /grafana | Grafana: dashboard met verkeer en fouten per dienst (data van Prometheus, intern) | ja |
