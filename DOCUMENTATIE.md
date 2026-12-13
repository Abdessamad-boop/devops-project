# Diensten

## Traefik

### algemeen doel
Traefik is een reverse proxy. Al het verkeer komt binnen bij Traefik en Traefik stuurt het door naar de juiste container op basis van het pad, bv. `/bookstack` gaat naar BookStack.

### motivatie
Traefik werd gezien in de les en werkt goed samen met Docker. Ik moet de routes niet apart instellen maar zet ze gewoon als labels bij elke dienst in `compose.yaml`. Bij Nginx Proxy Manager moet je alles klikken in een webinterface, dat staat dan niet in Git.

### technische opmerkingen
- `exposedByDefault: false`: een container is alleen bereikbaar als hij zelf `traefik.enable=true` heeft.
- De poorten 80 en 8080 hangen aan `127.0.0.1`, dus alleen mijn laptop zelf en Tailscale kunnen erbij, niet iemand op hetzelfde wifi.
- Traefik maakt geen certificaten aan, want Tailscale Funnel doet de HTTPS. Daarom zet de middleware `https-proto` de header `X-Forwarded-Proto: https`, anders denken Authelia en de andere diensten dat het verzoek http was.
- De Docker socket is alleen-lezen (`:ro`) gemount, omdat toegang tot de socket een risico is.
- Versie v3.6, want v3.5 werkte niet met Docker 29 (fout 400 bij de Docker API).
- Traefik geeft metrics door op poort 8082 voor Prometheus, die poort is niet publiek.

## Authelia

### algemeen doel
Authelia is een loginpagina met single sign-on. Je logt één keer in en kunt daarna aan al je diensten.

### motivatie
Ik wil niet dat iedereen op internet aan mijn notities of notebooks kan. Ik heb Authelia gekozen en niet Authentik of Keycloak, omdat Authelia maar één container is, weinig RAM gebruikt en met een paar yaml-bestanden werkt. Dat is beter voor een laptop.

### technische opmerkingen
- Traefik gebruikt de middleware `authelia` (forwardAuth): bij elk verzoek vraagt Traefik eerst aan Authelia of je ingelogd bent.
- Authelia draait op het pad `/authelia`.
- Gebruikers staan in `authelia/users_database.yml` met een argon2-hash. Dat bestand staat niet in Git, er is een voorbeeld `users_database.example.yml`.
- De geheimen (sessie, encryptie) staan in `.env`. Het domein wordt ingevuld met de template-filter van Authelia.
- `default_policy: deny`: alles is geblokkeerd tenzij een regel het toelaat.
- Authelia gebruikt SQLite, die database telt dus niet als de "app met database".

## Infopagina

### algemeen doel
Een simpele HTML-pagina die uitlegt hoe mijn setup werkt, met een schema en waarom elke dienst er staat.

### motivatie
Dat vraagt de opdracht. Ik gebruik nginx omdat dat de simpelste webserver is voor een paar statische bestanden.

### technische opmerkingen
- Staat op `/` en is publiek, er staan geen geheimen op.
- Traefik kiest altijd de langste regel, dus `/bookstack` gaat voor `/`. De infopagina krijgt alleen wat nergens anders bij past.
- De map `info/` wordt alleen-lezen in de container gezet.

## BookStack (met MariaDB)

### algemeen doel
BookStack is een wiki. Je maakt boeken met hoofdstukken en pagina's, en je kunt alles doorzoeken.

### motivatie
Ik gebruik het voor mijn notities van de lessen, met één boek per vak. Zo heb ik ze op elk toestel. OneNote en Notion staan bij een bedrijf. Wiki.js heb ik niet gekozen omdat het niet werkt onder een pad, en ik heb maar één adres.

### technische opmerkingen
- Dit is mijn app met database. De database is MariaDB.
- MariaDB zit alleen op het netwerk `bookstack-db` met `internal: true`. Traefik en het internet kunnen er niet bij, alleen BookStack en de backup-container.
- BookStack zit op twee netwerken: `proxy` voor Traefik en `bookstack-db` voor de database.
- `APP_URL` bevat `/bookstack` en Traefik haalt `/bookstack` weg met `stripprefix` voor het naar de container gaat.
- De wachtwoorden van de database en de `APP_KEY` staan in `.env`.
- Ik gebruik named volumes en geen mappen, omdat dat op Windows problemen met rechten geeft.
- BookStack heeft ook nog een eigen login voor de rechten in de wiki. Het standaard wachtwoord heb ik veranderd.

## Schaakapp (eigen app)

### algemeen doel
Een kleine webapp die ik zelf geschreven heb in Python met Flask. Ze toont mijn ratings (rapid, blitz, bullet) en mijn laatste 10 partijen van Chess.com.

### motivatie
Ik schaak veel en wil snel zien hoe mijn rating evolueert en hoe mijn laatste partijen gingen, zonder door de site van Chess.com te moeten klikken.

### technische opmerkingen
- De gegevens komen van de publieke API van Chess.com, ik heb geen sleutel nodig.
- De gebruikersnaam staat in `.env` (`CHESS_USERNAME`).
- De `Dockerfile` installeert eerst de requirements, zodat Docker die laag kan hergebruiken. De app draait met gunicorn en niet als root.
- Er is een health check op `/health`. Traefik stuurt pas verkeer naar de container als die healthy is. Met `start_interval: 2s` gaat dat snel bij het opstarten.
- Het image wordt gebouwd door GitHub Actions en staat op `ghcr.io/abdessamad-boop/schaakapp`, met de commit-hash als tag.
- Er zijn tests in `test_app.py` met pytest. De API van Chess.com wordt daarin vervangen door nepgegevens, zodat de tests niet van internet afhangen.

## Vaultwarden

### algemeen doel
Een wachtwoordmanager. Het is een lichte versie van de Bitwarden-server en werkt met de gewone Bitwarden-apps en browserextensie.

### motivatie
Ik wil mijn wachtwoorden zelf bijhouden en niet bij een bedrijf zoals LastPass. De officiële Bitwarden-server heeft veel containers en een zware database nodig. Vaultwarden is één container.

### technische opmerkingen
- Vaultwarden zit niet achter Authelia, want de Bitwarden-apps kunnen niet door de loginpagina van Authelia. Vaultwarden heeft zelf een sterke login met een masterwachtwoord.
- `SIGNUPS_ALLOWED` staat op false nadat ik mijn account gemaakt heb, anders kan iedereen een account maken.
- `DOMAIN` bevat het pad `/vaultwarden`. Traefik stuurt `/vaultwarden` door naar `/vaultwarden/`, anders laden de afbeeldingen en scripts niet.

## JupyterLab

### algemeen doel
Python-notebooks in de browser. Numpy, pandas, matplotlib en scikit-learn zijn al geïnstalleerd.

### motivatie
Ik studeer AI en maak veel oefeningen in notebooks. Zo kan ik op elke pc verder werken, ook op school. Google Colab kan ook, maar dan staan mijn bestanden bij Google en moet ik telkens alles opnieuw installeren.

### technische opmerkingen
- `base_url=/jupyter` zodat Jupyter onder het pad werkt.
- De token van Jupyter staat uit, omdat Authelia de toegang al beschermt.
- De notebooks in de map `work` worden bewaard in een volume en zitten in de backup.

## Grafana en Prometheus

### algemeen doel
Prometheus verzamelt metingen en Grafana toont die als grafieken. Ik zie hoeveel verzoeken er zijn per dienst, welke foutcodes en hoe snel de diensten antwoorden.

### motivatie
Zo zie ik of alles werkt en of er fouten zijn. Dit werd ook gezien in de les over monitoring. Uptime Kuma had ik ook kunnen nemen, maar dat werkt niet onder een pad.

### technische opmerkingen
- Traefik geeft de metingen, Prometheus haalt ze elke 15 seconden op en houdt ze 15 dagen bij.
- Prometheus zit alleen op het netwerk `monitoring` (intern), het is niet publiek.
- Grafana zit op `proxy` en `monitoring`.
- De databron en het dashboard worden automatisch ingeladen (provisioning), ik moet niets klikken.
- Grafana gebruikt auth proxy: Authelia stuurt de header `Remote-User` mee, dus je hoeft niet nog eens in te loggen.

## Backup (Restic)

### algemeen doel
Een container die elke dag een backup maakt met Restic.

### motivatie
Mijn wachtwoorden en notities staan op mijn laptop, als die kapot gaat wil ik niets kwijt zijn. Ik heb Restic gekozen omdat het automatisch versleutelt, alleen opslaat wat veranderd is en ook naar S3-opslag zoals Backblaze kan.

### technische opmerkingen
- Eerst een dump van de BookStack-database met `mariadb-dump`, want een kopie van de databasebestanden kan half geschreven zijn.
- Daarna een backup van de dump en van de volumes van Authelia, BookStack, Vaultwarden, JupyterLab en Grafana. Prometheus niet, dat zijn alleen metingen.
- Twee kopieën: lokaal in `backups/restic` en extern in Backblaze B2.
- Er blijven 7 dagelijkse, 4 wekelijkse en 3 maandelijkse backups over.
- De automatische backup wacht 10 minuten na het opstarten, zodat hij niet tegelijk loopt met een backup die ik met de hand start.
- Terugzetten heb ik getest: een boek in BookStack verwijderd en daarna teruggezet uit de backup. De commando's staan in de README.

# Deployment

Alles draait in Docker op mijn eigen Windows-laptop en staat in één `compose.yaml`. De laptop is bereikbaar via Tailscale Funnel: dat geeft een publiek adres (`https://abdessamad.tail6d35c4.ts.net`) en regelt de HTTPS. Funnel stuurt het verkeer naar poort 80 op `127.0.0.1`, en daar luistert Traefik. Omdat Funnel maar één adres geeft, gebruik ik paden in plaats van subdomeinen.

```
Internet
   |
Tailscale Funnel (https)
   |
Traefik  ---  Authelia (login)
   |
   +-- /            infopagina
   +-- /bookstack   BookStack ---- MariaDB    (intern netwerk)
   +-- /schaak      schaakapp
   +-- /vaultwarden Vaultwarden
   +-- /jupyter     JupyterLab
   +-- /grafana     Grafana ------ Prometheus (intern netwerk)
```

Bij elke push naar `main` start GitHub Actions (`.github/workflows/deploy.yml`). Eerst draait de job "testen" bij GitHub: die voert de tests van de schaakapp uit. Als die lukken, bouwt de job "bouwen" het image en zet het op `ghcr.io`, met de commit-hash als tag. De job "uitrollen" draait op mijn laptop via een self-hosted runner: die doet `git pull`, zet de commit-hash als `SCHAAKAPP_TAG` in `.env`, en doet `docker compose pull` en `docker compose up -d --remove-orphans`. Zo draait in productie altijd een vaste versie en geen `latest`, en kan ik terug naar een oude versie door een oude hash in `.env` te zetten. Zo staat elke wijziging automatisch online. De workflow start alleen bij een push naar `main`, dus pull requests van anderen kunnen geen code op mijn laptop laten draaien. De actions zijn vastgepind op een commit-hash.

## Zelf opzetten

1. Installeer Docker Desktop (met WSL2), Git en Tailscale.
2. Clone de repo en ga in de map.
3. Kopieer `.env.example` naar `.env` en vul alles in:
   - `DOMAIN`: je eigen Tailscale-adres
   - de Authelia-geheimen: lange willekeurige tekst, bv. met `docker run --rm authelia/authelia:4.39 authelia crypto rand --length 64 --charset alphanumeric`
   - `BOOKSTACK_APP_KEY`: met `docker run -it --rm --entrypoint /bin/bash lscr.io/linuxserver/bookstack:version-v26.03.3 appkey`
   - de andere wachtwoorden: willekeurige tekst
   - `EXTERNE_REPO` en de keys van Backblaze mogen leeg blijven, dan is de backup alleen lokaal
4. Kopieer `authelia/users_database.example.yml` naar `authelia/users_database.yml` en zet er een hash in met `docker run --rm authelia/authelia:4.39 authelia crypto hash generate argon2 --password 'JouwWachtwoord'`.
5. Start alles: `docker compose up -d --build`
6. Zet Funnel aan: `tailscale funnel --bg 80`
7. Ga naar `/vaultwarden/` en maak je account, zet daarna `VAULTWARDEN_SIGNUPS_ALLOWED=false` en doe opnieuw `docker compose up -d`.
8. Voor CI/CD: voeg een self-hosted runner toe bij de repo (Settings, Actions, Runners) en pas in `deploy.yml` de `working-directory` aan naar je eigen map.
