#!/usr/bin/env bash
# Re-download all raw inputs into data/raw/ (gitignored). Run from the repo root.
set -euo pipefail
R=data/raw; UA="Mozilla/5.0"
mkdir -p $R/sce/estatisticas $R/sce/caracteristicas $R/ine $R/bgri_2021 $R/eurostat

# ADENE / SCE
curl -sSL -A "$UA" -o $R/sce/caracteristicas_edificios_portugal.zip https://www.sce.pt/sce-files/caracteristicas_edificios_portugal.zip
curl -sSL -A "$UA" -o $R/sce/consumo_e_comerciais.xlsx https://www.sce.pt/sce-files/consumo_e_comerciais.xlsx
curl -sSL -A "$UA" https://www.sce.pt/estatisticas/download-de-informacao-estatistica/ \
  | grep -oE 'https://www.sce.pt/wp-content/uploads/[0-9/]+EstatisticasSCE_[^"]+\.csv' | sort -u \
  | (cd $R/sce/estatisticas && xargs -n1 curl -sSLO -A "$UA")
unzip -o -q $R/sce/caracteristicas_edificios_portugal.zip -d $R/sce/caracteristicas

# INE BGRI 2021 (mainland + Madeira; national files, ~250 MB zipped). HEAD requests fail on this host; GET works.
for r in CONT MAD; do
  curl -sS --max-time 1200 -o $R/bgri_2021/BGRI21_$r.zip https://mapas.ine.pt/download/filesGPG/2021/BGRI21_$r.zip
  unzip -o -q $R/bgri_2021/BGRI21_$r.zip -d $R/bgri_2021/BGRI21_$r
done

# INE indicators: one at a time (parallel requests get HTTP 429). No Dim1 = latest year only.
get() { for t in 1 2 3; do curl -sS --max-time 900 -o "$2" "https://www.ine.pt/ine/json_indicador/pindica.jsp?op=2&varcd=$1&lang=PT$3"; head -c 5 "$2" | grep -q '\[' && return; sleep 20; done; echo "FAILED $1" >&2; }
get 0011500 $R/ine/ind_0011500.json ""                    # overcrowding (occupancy level), 2021
get 0011624 $R/ine/ind_0011624.json ""                    # residents by rooms per occupant, 2021
get 0012748 $R/ine/ind_0012748.json ""                    # mean gross declared income / taxpayer, latest (2024)
get 0012748 $R/ine/ind_0012748_2021.json "&Dim1=S7A2021"  # same, 2021 (census year)
get 0012757 $R/ine/ind_0012757.json ""                    # median income after IRS, latest (~75% withheld)

# Eurostat ilc_mdes01: inability to keep home adequately warm, Portugal and EU-27, all households (home page context)
curl -sS --max-time 120 -o $R/eurostat/ilc_mdes01.json \
  "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/ilc_mdes01?format=JSON&lang=EN&geo=PT&geo=EU27_2020&hhcomp=TOTAL&rskpovth=TOTAL&unit=PC&sinceTimePeriod=2015"
