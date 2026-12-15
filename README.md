# Casas para viver

*An atlas of housing and climate in Portugal.*

**Casas para viver** ("homes to live in") is an open, bilingual (Portuguese and English) atlas that shows, parish by parish, which homes in Portugal need improving to protect the people in them from cold and heat. It is built only from open data: the residential energy certificates of the Energy Certification System (SCE, run by ADENE), the 2021 census (INE, BGRI) and INE income, rent, price and mortality statistics, with Eurostat series for context.

The site is at **[casasparaviver.org](https://casasparaviver.org/)**.

## What the atlas covers

- **The homes**: where walls or roofs lack insulation and where single glazing remains, for the 2,936 parishes of mainland Portugal and Madeira (2013 boundaries), and how much of the pattern building age explains. Energy classes by municipality.
- **The people**: income, age, overcrowding and renting set against the state of the homes; excess winter deaths and heat deaths among people aged 65 and over.
- **The data**: how far the certificates cover the housing stock, and how far they can be trusted.

The Azores are not included: no certificates are published for the region.

Every number on the site is computed by the code in this repository. The method is described in full in [`methods.md`](methods.md) (English) and [`methods.pt.md`](methods.pt.md) (Portuguese), which are also published on the site.

## Repository layout

| Path | Contents |
|---|---|
| `pipeline/` | Python package: reading and cleaning the certificates, matching them to parishes, census and regulation tables, statistics (including empirical-Bayes shrinkage), the output contract |
| `notebooks/` | The analysis, one notebook per group of questions. Each is kept as a [Jupytext](https://jupytext.readthedocs.io/) `.py` file (the source to edit) paired with an `.ipynb` holding the last run's outputs |
| `scripts/` | `download_data.sh` (raw data), `build_data.sh` (full data build), `class_mix.py`, `social_cards.py`, and checks of the raw data in `scripts/verify/` |
| `site/` | The website: SvelteKit, Svelte 5, D3, pre-rendered to static HTML |
| `site/static/data/` | The processed data the site reads (committed). See its [README](site/static/data/README.md) for every file and column |
| `methods.md`, `methods.pt.md` | Method documentation |
| `*-plan.md`, `site-proposal.md`, `backlog.md`, `proposals/` | Planning and design documents |

## Data

### Processed data

The parish and municipality tables in [`site/static/data/`](site/static/data/) are ready to reuse. Each share comes with its number of certificates, an adjusted estimate for small parishes and a 95% interval. [`site/static/data/README.md`](site/static/data/README.md) documents every file, column and rule, and `manifest.json` records the build, its inputs and their checksums. A plain-language data dictionary is on the site.

### Raw data

The raw inputs (about 2 GB) are not in git. Download them into `data/raw/` from the repository root with:

```sh
bash scripts/download_data.sh
```

This fetches the ADENE/SCE certificate files and monthly statistics, the INE BGRI 2021 census areas (mainland and Madeira), the INE indicators and the Eurostat series. The INE requests run one at a time to stay within the API's rate limit, so the script can take a while.

`data/interim/` (`certificates.parquet`, `parishes.geojson`) is not downloaded: the notebooks rebuild it from `data/raw/`.

## Building

### Requirements

- **Python 3** in a virtual environment at `.venv/`, with `pandas`, `numpy`, `geopandas`, `pyogrio`, `pyarrow`, `matplotlib`, `jupyter` and `jupytext`.
- **Node.js** at the version in [`.node-version`](.node-version), for the site and for `mapshaper` (installed with `npm install` at the repository root).

### Rebuild the data

```sh
npm install                 # mapshaper, used to simplify the parish boundaries
bash scripts/build_data.sh
```

The script runs the notebooks in a fixed order, then `scripts/class_mix.py` and `scripts/social_cards.py`, and writes the results to `site/static/data/`. All outputs of one run share a build id, and each notebook checks that the files it reads come from the same build.

### Run the site

```sh
cd site
npm ci
npm run dev       # development server
npm run check     # data contract, translation keys and Svelte checks
npm run build     # static site in site/build/
npm run preview   # serve the built site
```

`npm run check` fails if a data file breaks the contract the site expects or if a message key is missing from either language. `npm run build` fails on any broken internal link. Set `BASE_PATH` (for example `BASE_PATH=/casasparaviver`) to build for a sub-path.

All site text is in `site/src/lib/i18n/pt.json` and `en.json`; the page list and the Portuguese and English URLs are in `site/src/lib/routes.js`.

### Publishing

Every push to `main` runs [`.github/workflows/pages.yml`](.github/workflows/pages.yml), which checks and builds the site and publishes it to GitHub Pages.

## Contributing

Corrections and suggestions are welcome, whether to the data, the method or the wording. Open an issue or a pull request, or write to geral@casasparaviver.org. When changing an analysis, edit the notebook's `.py` file, not the `.ipynb`.

## Licence

- **Code**: [MIT](LICENSE).
- **Data and texts** produced by this project (including `site/static/data/` and the method documents): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Please cite *Casas para viver* and the build id in `site/static/data/manifest.json`.
- **Source data** (ADENE SCE, INE, Eurostat) keep their own terms of use.
- **Fonts** are distributed under the SIL Open Font License; their licence files sit next to them.
