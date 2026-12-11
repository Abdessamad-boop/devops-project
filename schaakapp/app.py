# Schaakapp: toont mijn ratings en laatste partijen van Chess.com
import os
from datetime import datetime

import requests
from flask import Flask, render_template

app = Flask(__name__)

USERNAME = os.environ.get("CHESS_USERNAME", "patroonChess")
API = "https://api.chess.com/pub/player/"
# Chess.com vraagt om een User-Agent mee te sturen
HEADERS = {"User-Agent": "schaakapp (DevOps schoolproject AP Hogeschool)"}

REMISE = {"agreed", "repetition", "stalemate", "insufficient", "50move", "timevsinsufficient"}


def get_json(url):
    antwoord = requests.get(url, headers=HEADERS, timeout=10)
    antwoord.raise_for_status()
    return antwoord.json()


def haal_ratings(user):
    stats = get_json(API + user.lower() + "/stats")
    ratings = {}
    for sleutel, naam in [("chess_rapid", "Rapid"), ("chess_blitz", "Blitz"), ("chess_bullet", "Bullet")]:
        if sleutel in stats:
            ratings[naam] = stats[sleutel]["last"]["rating"]
    return ratings


def haal_partijen(user, aantal=10):
    archieven = get_json(API + user.lower() + "/games/archives")["archives"]
    partijen = []
    # Chess.com geeft de partijen per maand, we beginnen bij de laatste maand
    for url in reversed(archieven):
        partijen += get_json(url)["games"]
        if len(partijen) >= aantal:
            break
    partijen.sort(key=lambda p: p["end_time"], reverse=True)

    resultaat = []
    for p in partijen[:aantal]:
        ik_wit = p["white"]["username"].lower() == user.lower()
        ik = p["white"] if ik_wit else p["black"]
        tegenstander = p["black"] if ik_wit else p["white"]

        if ik["result"] == "win":
            uitslag = "Winst"
        elif ik["result"] in REMISE:
            uitslag = "Remise"
        else:
            uitslag = "Verlies"

        resultaat.append({
            "datum": datetime.fromtimestamp(p["end_time"]).strftime("%d/%m/%Y %H:%M"),
            "type": p.get("time_class", "?").capitalize(),
            "kleur": "Wit" if ik_wit else "Zwart",
            "tegenstander": tegenstander["username"],
            "tegenstander_rating": tegenstander.get("rating", "?"),
            "uitslag": uitslag,
            "link": p.get("url", "#"),
        })
    return resultaat


@app.route("/")
def index():
    try:
        ratings = haal_ratings(USERNAME)
        partijen = haal_partijen(USERNAME)
        fout = None
    except requests.RequestException as e:
        ratings, partijen, fout = {}, [], str(e)
    return render_template("index.html", user=USERNAME, ratings=ratings, partijen=partijen, fout=fout)


@app.route("/health")
def health():
    # gebruikt door de health check in compose.yaml
    return {"status": "ok"}
