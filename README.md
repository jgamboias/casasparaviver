# Casas para viver

## Data not in git

Raw inputs live in `data/` (gitignored, about 2 GB). Download them all from the repo root with:

```sh
bash scripts/download_data.sh
```

It fetches the ADENE/SCE certificate files, the INE BGRI 2021 census areas (mainland and Madeira), the INE indicators and the Eurostat series into `data/raw/`. The INE requests run one at a time and can take several minutes.

`data/interim/` (`certificates.parquet`, `parishes.geojson`) is not downloaded: the notebooks rebuild it from `data/raw/`. To rebuild the processed data in `site/static/data/` (committed), run:

```sh
bash scripts/build_data.sh
```
