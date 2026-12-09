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
get() { for t in 1 2 3; do curl -sS --max-time 900 -o "$2" "https://www.ine.pt/ine/json_indicador/pindica.jsp?op=2&varcd=$1&lang=PT$3"; grep -q '"Dados"' "$2" && return; sleep 60; done; rm -f "$2"; echo "FAILED $1 $3" >&2; }  # an error reply (rate limit, bad code) has no "Dados"
get 0011500 $R/ine/ind_0011500.json ""                    # overcrowding (occupancy level), 2021
get 0011624 $R/ine/ind_0011624.json ""                    # residents by rooms per occupant, 2021
get 0012748 $R/ine/ind_0012748.json ""                    # mean gross declared income / taxpayer, latest (2024)
get 0012748 $R/ine/ind_0012748_2021.json "&Dim1=S7A2021"  # same, 2021 (census year)
get 0012757 $R/ine/ind_0012757.json ""                    # median income after IRS, latest (~75% withheld)
get 0012600 $R/ine/ind_0012600_2024.json "&Dim1=S7A2024"  # median rent €/m² of new leases, 2024 (latest year), municípios
# median sale value €/m² of family dwellings, 2024, one file per dwelling category (H1 total, H11 new, H12 existing;
# all categories at once: empty body). Filters take the category's cat_id, not its categ_cod.
curl -sS --max-time 120 -o $R/ine/meta_0012255.json "https://www.ine.pt/ine/json_indicador/pindicaMeta.jsp?varcd=0012255&lang=PT"
for c in $(python3 -c "import json; d=json.load(open('$R/ine/meta_0012255.json'))[0]; print(' '.join(v[0]['cat_id'] for c in d['Dimensoes']['Categoria_Dim'] for k, v in c.items() if k.startswith('Dim_Num3_')))"); do
  sleep 5; get 0012255 $R/ine/ind_0012255_2024_$c.json "&Dim1=S7A2024&Dim3=$c"
done

# INE 0012100: weekly deaths by place of residence (down to NUTS III) and age group, from week 1 of 2021. The API
# takes one week per request (a list of weeks, or no filter, returns an empty body); faster than one request every
# ~5 s gets HTTP 429 for a while. Weeks already held are skipped.
mkdir -p $R/ine/deaths_weekly
curl -sS --max-time 120 -o $R/ine/meta_0012100.json "https://www.ine.pt/ine/json_indicador/pindicaMeta.jsp?varcd=0012100&lang=PT"
for w in $(python3 -c "import json; d=json.load(open('$R/ine/meta_0012100.json'))[0]; print(' '.join(v[0]['cat_id'] for c in d['Dimensoes']['Categoria_Dim'] for k, v in c.items() if k.startswith('Dim_Num1_')))"); do
  [ -s $R/ine/deaths_weekly/$w.json ] || { sleep 5; get 0012100 $R/ine/deaths_weekly/$w.json "&Dim1=$w&Dim3=T"; }
done

# Eurostat ilc_mdes01: inability to keep home adequately warm, all countries, all households (home page context; EU rank)
curl -sS --max-time 120 -o $R/eurostat/ilc_mdes01.json \
  "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/ilc_mdes01?format=JSON&lang=EN&hhcomp=TOTAL&rskpovth=TOTAL&unit=PC&sinceTimePeriod=2015"

# SCE regulation (reference for the method review; not read by the pipeline). Text copies in regulation/txt/.
# 2020 regime: DL 101-D/2020, Portaria 138-I/2021, Manual SCE (Despacho 6476-H/2021; consolidated by ADENE with
# Despacho 9216/2021, Despacho 12935-B/2023 and Decl. Retificação 80/2024). 2013 regime: Portaria 349-B/2013, Despachos 15793-E…L/2013.
G=$R/regulation; mkdir -p $G/txt
curl -sSL -A "$UA" -o $G/manual_sce_consolidado.pdf https://www.sce.pt/wp-content/uploads/2024/02/Manual-SCE-05022023.pdf
curl -sSL -A "$UA" -o $G/despacho_6476-H_2021_dr.pdf https://www.aiccopn.pt/wp-content/uploads/2021/11/0006600316.pdf
curl -sSL -A "$UA" -o $G/dl_101-D_2020.pdf https://content.voltimum.com/pt/14157/dl_101_d_2020_re_destaques_0.pdf
curl -sSL -A "$UA" -o $G/portaria_138-I_2021.pdf https://content.voltimum.com/pt/14160/portaria_n.o_138_i_2021_re_destaques.pdf
F=https://fenix.ciencias.ulisboa.pt/downloadFile
curl -sSL -A "$UA" -o $G/portaria_349-B_2013.pdf "$F/1126037345801445/Portaria%20349-B-2013.pdf"
for x in E:1126037345801450 F:1126037345801449 G:1126037345801451 H:1126037345801452 I:1126037345801453 K:1126037345801455 L:1126037345801454; do
  curl -sSL -A "$UA" -o $G/despacho_15793-${x%%:*}_2013.pdf "$F/${x#*:}/Despacho%20(extrato)%2015793-${x%%:*}-2013.pdf"
done
for f in $G/*.pdf; do pdftotext -layout "$f" $G/txt/$(basename "${f%.pdf}").txt; done
