"""The residential certificate table shared by every notebook: one row per certificate with its 2013 parish
code, construction period, climate zones and envelope flags. Built once and cached in data/interim/ (gitignored).

The cache is rebuilt whenever any input file or pipeline module changes: a sidecar JSON stores the md5 of every
input (SCE detail and envelope files, the INE parish list, the manual crosswalk) and of the pipeline modules used."""
import hashlib, json
from pathlib import Path
import pandas as pd
from . import parishes as _parishes, envelope as _envelope, census as _census
from .parishes import ine_parishes, build_crosswalk, MANUAL
from .envelope import certificate_flags, glazing_orientation
from .census import PERIODS, attributes

ENVELOPE_FILES = ["Residenciais - Delhalhe.csv", "Residenciais - Envolventes Paredes.csv",
                  "Residenciais - Envolventes Coberturas.csv", "Residenciais - Envidraçados.csv"]
# INE parishes with ≥ 500 family dwellings that may legitimately have no certificate (none known today).
NO_CERTIFICATE_OK: set[str] = set()

def sce_dir(root: Path) -> Path:
    return root / "data/raw/sce/caracteristicas/Características_Edificios_Portugal"

def md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()

def inputs(root: Path) -> dict:
    files = [sce_dir(root) / f for f in ENVELOPE_FILES] + [root / "data/raw/ine/ind_0011500.json", MANUAL]
    files += [Path(m.__file__) for m in (_parishes, _envelope, _census)] + [Path(__file__)]
    return {str(p.relative_to(root)): md5(p) for p in files}

def load(root: Path, rebuild=False) -> pd.DataFrame:
    cache = root / "data/interim/certificates.parquet"
    meta = cache.with_suffix(".meta.json")
    want = inputs(root)
    if cache.exists() and meta.exists() and not rebuild and json.loads(meta.read_text()) == want:
        return pd.read_parquet(cache)
    det = pd.read_csv(sce_dir(root) / "Residenciais - Delhalhe.csv", dtype=str)
    det = det.rename(columns={"Det_ID_Certificado": "id", "Período_Construcao_Geral": "period_raw",
                              "Zona Climática de Inverno": "zone_winter", "Zona Climática de Verão": "zone_summer"})
    pairs = det[["Distrito", "Concelho", "Freguesia_Fiscal"]].value_counts(dropna=False).rename("n").reset_index()
    ine = ine_parishes(root / "data/raw/ine/ind_0011500.json")
    cw = build_crosswalk(pairs, ine).merge(pairs, on=["Distrito", "Concelho", "Freguesia_Fiscal"])
    det = det.merge(cw[["Distrito", "Concelho", "Freguesia_Fiscal", "code", "match"]],
                    on=["Distrito", "Concelho", "Freguesia_Fiscal"], how="left")
    assert det.code.dropna().str[:4].groupby(det.Concelho).nunique().max() == 1, "a concelho maps to two municípios"
    # município of every certificate, matched or not (concelho → município through the matched ones)
    conc = det.dropna(subset=["code"]).assign(m=lambda d: d.code.str[:4]).groupby("Concelho").m.first()
    det["mun_code"] = det.Concelho.map(conc)
    det["period"] = det.period_raw.map({k: v[0] for k, v in PERIODS.items()})
    det["band"] = det.period_raw.map({k: v[1] for k, v in PERIODS.items()})
    det["madeira"] = det.Distrito.eq("FUNCHAL")
    det = det.join(certificate_flags(sce_dir(root), det.id), on="id")
    det = det.join(glazing_orientation(sce_dir(root), det.id), on="id")

    # A parish with many dwellings and no certificate is a matching failure, not a measurement.
    dw = attributes([root / "data/raw/bgri_2021/BGRI21_CONT/BGRI21_CONT.gpkg", root / "data/raw/bgri_2021/BGRI21_MAD/BGRI21_MAD.gpkg"],
                    ["N_ALOJAMENTOS_FAMILIARES"]).N_ALOJAMENTOS_FAMILIARES
    empty = set(dw[dw >= 500].index) - set(det.code.dropna()) - NO_CERTIFICATE_OK
    assert not empty, f"parishes with ≥500 dwellings and no certificate (fix pipeline/crosswalk_manual.csv): {sorted(empty)}"

    cache.parent.mkdir(parents=True, exist_ok=True)
    det.to_parquet(cache, index=False)
    meta.write_text(json.dumps(want, indent=1))
    return det
