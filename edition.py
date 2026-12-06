"""Page copy keyed to entry numbers in the final Wabi supplement."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATE_CHECK = (
    "First publications: 00:01–22:55 UTC. UTC 22:55–24:00 was not fully searched.\n"
    "This edition was not padded with neighbor-day items."
)

# These abbreviations follow the supplement when source_name differs.
SOURCE_LABELS = {2: "Yonhap", 9: "Irish Times", 10: "MarineLog / Reuters",
                 15: "ProtoThema", 20: "Yahoo Australia", 24: "The Telegraph",
                 25: "UNB"}

# Headline line breaks are set in type for the lead grid.
LEADS = {
    1: ("LATIN AMERICA / TRADE", "Lula breaks with\nMercosur trade rules", "trade"),
    10: ("MIDDLE EAST / SHIPPING", "Two tankers hit\nnear Hormuz", "tanker"),
    17: ("EUROPE / UKRAINE", "Zelenskiy says\nRussian strikes\nkill four", "city"),
    6: ("ASIA / CHINA", "Fujian tunnel\nfire kills 26", "tunnel"),
    3: ("NORTH AMERICA / U.S.", "Trump seeks\n$1.5tn for defense", "forum"),
    4: ("MIDDLE EAST / IRAN", "Iran open to U.S.\ntalks, says president", "talks"),
    11: ("ASIA / PAKISTAN", "Mine attack kills five;\nforeigners taken\nhostage", "mine"),
    8: ("AFRICA / ELECTION", "Gambia votes as\nBarrow seeks\nthird term", "ballot"),
    23: ("NORTH AMERICA / TECH", "FBI warns of AI\nhelping hackers", "chip"),
    27: ("NORTH AMERICA / U.S.", "U.S. Army executes\nFort Hood shooter", "courthouse"),
    28: ("EUROPE / ITALY", "Meloni plans\n€2.5bn in energy aid", "energy"),
    31: ("OCEANIA / AUSTRALIA", "Australia plans\nbudget savings", "budget"),
}

STATUS_LABELS = {17: "CLAIM", 27: "CONFIRMED"}
HERO_DEK = ("At a summit in Uruguay, Brazil’s president said his country would break "
            "the bloc’s rule on negotiating trade deals jointly.")

SHORTS = {
    2: "South Korea, Mercosur to resume trade talks",
    5: "Japan weighs up to $18.8bn a year in household aid",
    7: "U.S. urges UN to blacklist South Sudan’s Machar and Malong",
    9: "Irish lobby warns EU digital tax risks U.S. retaliation",
    12: "Vietnam proposes preferential trade pact with Mercosur",
    13: "Canada lobbies U.S. state officials on tariffs at Disneyland",
    14: "MI6 chief says conflict with Russia is not inevitable",
    15: "ECB officials leave December rate rise open in Athens",
    16: "Argentina has no plans to tap $5bn China swap",
    18: "Doha Forum leaders voice frustration over Iran war and Gaza strikes",
    19: "U.S. Congress weighs options to avert shutdown",
    20: "Australia delays truck road fee rise by six months",
    21: "Ghanaian nurse’s case tests U.S. deportation policy",
    22: "Mercedes deal keeps German plants open, adds work hours",
    24: "Police use water cannon in Vannes banquet clashes",
    25: "Bangladesh adviser vows to protect Hill Tracts peace",
    26: "Serbian student movement says next government would halt arms exports to Israel",
    29: "Brazil’s Lula has minor medical procedures",
    30: "U.S. admiral points to Chinese weapon test in space",
    32: "Montreal protesters urge Quebec to reopen immigration program",
    33: "Machado joins Venezuelan pilgrims at patron saint’s shrine",
}


def load_edition():
    with (ROOT / "data" / "stories.json").open(encoding="utf-8") as source:
        data = json.load(source)
    return data["edition"], {story["id"]: story for story in data["stories"]}


def clock(story):
    return story["published_utc"][11:16]


def source_label(story):
    return SOURCE_LABELS.get(story["id"], story["source_name"])
