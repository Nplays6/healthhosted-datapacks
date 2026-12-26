# Healthhosted food data packs

Offline food packs for the Healthhosted app: product name, brand, barcode, energy, protein, carbohydrates, fat (per 100 g / 100 ml) and Nutri-Score.

| File | Region |
|---|---|
| `food_dach.db.gz` | Germany, Austria, Switzerland |
| `food_uk.db.gz` | United Kingdom |
| `food_fr.db.gz` | France |
| `food_es.db.gz` | Spain |
| `food_europe.db.gz` | Europe including Switzerland and the United Kingdom |
| `food_us.db.gz` | United States |
| `food_ca.db.gz` | Canada |
| `food_latam.db.gz` | Latin America |
| `food_asia.db.gz` | Asia |
| `food_oceania.db.gz` | Oceania |
| `food_mea.db.gz` | Middle East and Africa |

Product counts and file sizes are in `index.json`. Each file is a gzip-compressed SQLite database with one table `products`.
Missing or implausible values are empty (NULL). The packs are rebuilt automatically once a month.

Download: `https://github.com/Nplays6/healthhosted-datapacks/releases/download/packs/food_<region>.db.gz`

## Source and license

Data from [Open Food Facts](https://world.openfoodfacts.org) and its contributors.
The databases are made available under the [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/);
individual contents under the [Database Contents License](https://opendatacommons.org/licenses/dbcl/1-0/).
If you share a modified version of these databases, you have to do so under the ODbL and name Open Food Facts as the source.

Open Food Facts data is collected by volunteers. No guarantee for correctness or completeness.

## Rebuild

```sh
curl -sL https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz | gunzip | python3 tool/build_packs.py out
```
