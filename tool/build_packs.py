#!/usr/bin/env python3
"""Builds Healthhosted food packs from the Open Food Facts CSV export (read from stdin).

Usage:
  curl -sL https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz \
    | gunzip | python3 build_packs.py OUTPUT_DIR

Data: Open Food Facts, https://world.openfoodfacts.org, Open Database License (ODbL).
"""
import csv
import gzip
import json
import math
import os
import shutil
import sqlite3
import sys
from datetime import date

EUROPE = """albania andorra austria belarus belgium bosnia-and-herzegovina bulgaria croatia cyprus
czech-republic denmark estonia finland france germany greece hungary iceland ireland italy kosovo latvia
liechtenstein lithuania luxembourg malta moldova monaco montenegro netherlands north-macedonia norway poland
portugal romania san-marino serbia slovakia slovenia spain sweden switzerland ukraine united-kingdom""".split()

LATAM = """argentina bolivia brazil chile colombia costa-rica cuba dominican-republic ecuador el-salvador guatemala
honduras mexico nicaragua panama paraguay peru puerto-rico uruguay venezuela""".split()

ASIA = """bangladesh cambodia china hong-kong india indonesia japan kazakhstan malaysia mongolia myanmar nepal
pakistan philippines singapore south-korea sri-lanka taiwan thailand uzbekistan vietnam""".split()

MIDEAST_AFRICA = """algeria angola bahrain cameroon cote-d-ivoire egypt ethiopia ghana iran iraq israel jordan kenya
kuwait lebanon libya madagascar mauritius morocco nigeria oman qatar reunion saudi-arabia senegal south-africa
tanzania tunisia turkey uganda united-arab-emirates""".split()

PACKS = {
    "dach": ["germany", "austria", "switzerland"],
    "uk": ["united-kingdom"],
    "fr": ["france"],
    "es": ["spain"],
    "europe": EUROPE,
    "us": ["united-states"],
    "ca": ["canada"],
    "latam": LATAM,
    "asia": ASIA,
    "oceania": ["australia", "new-zealand", "fiji", "new-caledonia", "french-polynesia"],
    "mea": MIDEAST_AFRICA,
}


def number(text, limit):
    try:
        value = float(text)
    except ValueError:
        return None
    if not math.isfinite(value) or value < 0 or value > limit:
        return None
    return round(value, 1)


def clean(text, length):
    return " ".join(text.split())[:length]


def main(out):
    csv.field_size_limit(1 << 30)
    lines = (raw.decode("utf-8", "replace").replace("\0", "") for raw in sys.stdin.buffer)
    reader = csv.reader(lines, delimiter="\t", quoting=csv.QUOTE_NONE)
    header = next(reader)
    col = {name: header.index(name) for name in (
        "code", "product_name", "brands", "countries_tags",
        "energy-kcal_100g", "proteins_100g", "carbohydrates_100g", "fat_100g", "nutriscore_grade")}
    dbs = {}
    for pack in PACKS:
        path = os.path.join(out, f"food_{pack}.db")
        if os.path.exists(path):
            os.remove(path)
        db = sqlite3.connect(path)
        db.execute("PRAGMA journal_mode=OFF")
        db.execute("PRAGMA synchronous=OFF")
        db.execute("CREATE TABLE products (barcode TEXT PRIMARY KEY, name TEXT NOT NULL, brand TEXT, "
                   "kcal REAL, protein REAL, carbs REAL, fat REAL, nutriscore TEXT) WITHOUT ROWID")
        dbs[pack] = db
    wanted = {pack: {"en:" + c for c in countries} for pack, countries in PACKS.items()}
    read = 0
    for row in reader:
        read += 1
        if len(row) != len(header):
            continue
        tags = set(row[col["countries_tags"]].split(","))
        packs = [p for p, countries in wanted.items() if tags & countries]
        if not packs:
            continue
        code = row[col["code"]].strip()
        name = clean(row[col["product_name"]], 120)
        if not (code.isascii() and code.isdigit() and 8 <= len(code) <= 14) or not name:
            continue
        kcal = number(row[col["energy-kcal_100g"]], 900)
        macros = [number(row[col[k]], 100) for k in ("proteins_100g", "carbohydrates_100g", "fat_100g")]
        # Missing or impossible values stay empty (NULL), they are never shown as zero.
        if None not in macros and sum(macros) > 105:
            macros = [None, None, None]
        grade = row[col["nutriscore_grade"]].strip().lower()
        grade = grade if grade in ("a", "b", "c", "d", "e") else None
        brand = clean(row[col["brands"]].split(",")[0], 60) or None
        for pack in packs:
            dbs[pack].execute("INSERT OR IGNORE INTO products VALUES (?,?,?,?,?,?,?,?)",
                              (code, name, brand, kcal, *macros, grade))
    index = {"source": "Open Food Facts", "license": "ODbL 1.0", "built": date.today().isoformat(), "packs": {}}
    for pack, db in dbs.items():
        count = db.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        db.commit()
        db.execute("VACUUM")
        db.close()
        path = os.path.join(out, f"food_{pack}.db")
        with open(path, "rb") as src, gzip.open(path + ".gz", "wb", compresslevel=9) as dst:
            shutil.copyfileobj(src, dst)
        index["packs"][pack] = {"products": count, "bytes": os.path.getsize(path + ".gz"),
                                "unpackedBytes": os.path.getsize(path)}
    with open(os.path.join(out, "index.json"), "w") as f:
        json.dump(index, f, indent=2)
    print("rows read:", read)
    print(json.dumps(index, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
