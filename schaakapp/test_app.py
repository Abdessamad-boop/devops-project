# Tests voor de schaakapp. De API van Chess.com wordt vervangen door nepgegevens,
# zodat de tests niet afhangen van internet.
import app as schaakapp

NEP = {
    "stats": {"chess_rapid": {"last": {"rating": 1234}}, "chess_blitz": {"last": {"rating": 900}}},
    "archives": {"archives": ["maand1"]},
    "maand1": {"games": [
        {"end_time": 1700000003, "time_class": "rapid", "url": "u",
         "white": {"username": "patroonChess", "rating": 1200, "result": "win"},
         "black": {"username": "tegenstander", "rating": 1250, "result": "resigned"}},
        {"end_time": 1700000002, "time_class": "rapid", "url": "u",
         "white": {"username": "tegenstander", "rating": 1250, "result": "win"},
         "black": {"username": "patroonchess", "rating": 1200, "result": "checkmated"}},
        {"end_time": 1700000001, "time_class": "blitz", "url": "u",
         "white": {"username": "patroonChess", "rating": 1200, "result": "agreed"},
         "black": {"username": "tegenstander", "rating": 1250, "result": "agreed"}},
    ]},
}


def nep_get_json(url):
    return NEP[url.rsplit("/", 1)[-1]]


def test_ratings(monkeypatch):
    monkeypatch.setattr(schaakapp, "get_json", nep_get_json)
    assert schaakapp.haal_ratings("patroonChess") == {"Rapid": 1234, "Blitz": 900}


def test_uitslagen(monkeypatch):
    monkeypatch.setattr(schaakapp, "get_json", nep_get_json)
    partijen = schaakapp.haal_partijen("patroonChess")
    assert [p["uitslag"] for p in partijen] == ["Winst", "Verlies", "Remise"]
    assert partijen[1]["kleur"] == "Zwart"


def test_pagina_en_health(monkeypatch):
    monkeypatch.setattr(schaakapp, "get_json", nep_get_json)
    client = schaakapp.app.test_client()
    assert client.get("/").status_code == 200
    assert client.get("/health").json == {"status": "ok"}
