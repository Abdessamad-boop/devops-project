# DevOps project: self-hosted setup

Adres: https://abdessamad.tail6d35c4.ts.net/

De documentatie staat op die pagina. De login om alles te bekijken staat in mijn inzending op DigitAP.

## Secrets

Alle secrets staan in `.env`, dat bestand staat niet in Git. Kopieer `.env.example` naar `.env` en vul het in. Voor de wachtwoorden en geheimen mag je lange willekeurige tekst gebruiken.

Twee uitzonderingen:
- `BOOKSTACK_APP_KEY` maak je met `docker run -it --rm --entrypoint /bin/bash lscr.io/linuxserver/bookstack:version-v26.03.3 appkey`
- `AWS_ACCESS_KEY_ID` en `AWS_SECRET_ACCESS_KEY` zijn een application key van Backblaze B2

De gebruikers van Authelia staan in `authelia/users_database.yml`, ook niet in Git. Het wachtwoord staat erin als hash, die maak je met `docker run --rm authelia/authelia:4.39 authelia crypto hash generate argon2 --password 'wachtwoord'`.

## Manuele stappen

1. Docker Desktop, Git en Tailscale installeren
2. `.env` en `authelia/users_database.yml` aanmaken
3. `docker compose up -d --build`
4. `tailscale funnel --bg 80`
5. Een account maken in Vaultwarden en daarna `VAULTWARDEN_SIGNUPS_ALLOWED=false` zetten
6. Het standaard wachtwoord van BookStack (`admin@admin.com` / `password`) veranderen
7. Een self-hosted runner toevoegen bij de repo voor de CI/CD
