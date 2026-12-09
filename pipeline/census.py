"""BGRI 2021: parish aggregates and 2013-parish geometry (BGRI 2021 follows CAOP 2020 = 2013 parishes)."""
import geopandas as gpd, pandas as pd

BANDS = ["N_EDIFICIOS_CONSTR_ANTES_1945", "N_EDIFICIOS_CONSTR_1946_1980", "N_EDIFICIOS_CONSTR_1981_2000",
         "N_EDIFICIOS_CONSTR_2001_2010", "N_EDIFICIOS_CONSTR_2011_2021"]
SUMS = BANDS + ["N_EDIFICIOS_CLASSICOS", "N_ALOJAMENTOS_FAMILIARES", "N_ALOJAMENTOS_FAM_CLASS_RHABITUAL",
                "N_INDIVIDUOS", "N_INDIVIDUOS_65_OU_MAIS", "N_EDIFICIOS_COM_NECESSIDADES_REPARACAO"]

def parishes(bgri_paths, simplify_m=None):
    """One row per parish: sums of SUMS + dissolved geometry in EPSG:3763 (Madeira reprojected)."""
    parts = []
    for p in bgri_paths:
        g = gpd.read_file(p, columns=["DTMNFR21"] + SUMS)
        g = g.to_crs(3763) if g.crs.to_epsg() != 3763 else g
        parts.append(g.dissolve("DTMNFR21", aggfunc="sum"))
    g = pd.concat(parts)
    g.index.name = "code"
    if simplify_m:
        g["geometry"] = g.geometry.simplify(simplify_m, preserve_topology=True)
    return g

# SCE construction period -> (ordered label, BGRI band)
PERIODS = {
    "anterior a 1918":   ("≤1918",      "N_EDIFICIOS_CONSTR_ANTES_1945"),
    "entre 1919 a 1945": ("1919–1945",  "N_EDIFICIOS_CONSTR_ANTES_1945"),
    "entre 1946 a 1960": ("1946–1960",  "N_EDIFICIOS_CONSTR_1946_1980"),
    "entre 1961 a 1970": ("1961–1970",  "N_EDIFICIOS_CONSTR_1946_1980"),
    "entre 1971 a 1980": ("1971–1980",  "N_EDIFICIOS_CONSTR_1946_1980"),
    "entre 1981 a 1990": ("1981–1990",  "N_EDIFICIOS_CONSTR_1981_2000"),
    "entre 1991 a 1995": ("1991–1995",  "N_EDIFICIOS_CONSTR_1981_2000"),
    "entre 1996 a 2000": ("1996–2000",  "N_EDIFICIOS_CONSTR_1981_2000"),
    "entre 2001 a 2005": ("2001–2005",  "N_EDIFICIOS_CONSTR_2001_2010"),
    "após 2006":         ("após 2006",  None),  # open-ended (2006 to today): split over bands by band_weights()
    "entre 2006 a 2010": ("2006–2010",  "N_EDIFICIOS_CONSTR_2001_2010"),
    "entre 2011 a 2013": ("2011–2013",  "N_EDIFICIOS_CONSTR_2011_2021"),
    "entre 2014 a 2020": ("2014–2020",  "N_EDIFICIOS_CONSTR_2011_2021"),
    "após 2021":         ("após 2021",  None),  # built after the 2021 census: not in the BGRI stock
}
PERIOD_ORDER = [v[0] for v in PERIODS.values()]
OPEN_PERIOD = "após 2006"
# the closed periods the open-ended "após 2006" overlaps, and their census band (None: after the census)
OPEN_SPLIT = {"2006–2010": "N_EDIFICIOS_CONSTR_2001_2010", "2011–2013": "N_EDIFICIOS_CONSTR_2011_2021",
              "2014–2020": "N_EDIFICIOS_CONSTR_2011_2021", "após 2021": None}

def band_weights(det: pd.DataFrame) -> pd.DataFrame:
    """One row per certificate × census band, with a weight `w`, for comparisons with the census stock.

    A certificate of a closed period gets its band with w = 1. A certificate "após 2006" (an open-ended SCE label,
    used throughout the file for buildings from 2006 to today) is split over the bands pro rata to its município's
    certificates in 2006–2010, 2011–2013, 2014–2020 and "após 2021" (the national shares where the município has none);
    the part that falls after the census drops out. Certificates "após 2021" drop out. Columns: `row` (index label of
    `det`), `band`, `w`."""
    closed = det[det.band.notna()]
    out = [pd.DataFrame({"row": closed.index, "band": closed.band.values, "w": 1.0})]
    src = det[det.period.isin(OPEN_SPLIT)]
    nat = src.period.value_counts(normalize=True).reindex(list(OPEN_SPLIT), fill_value=0)
    mun = pd.crosstab(src.mun_code, src.period, normalize="index").reindex(columns=list(OPEN_SPLIT), fill_value=0)
    op = det[det.period.eq(OPEN_PERIOD)]
    shares = mun.reindex(op.mun_code.values).set_axis(op.index)
    missing = shares.isna().any(axis=1) | shares.sum(axis=1).eq(0)
    shares.loc[missing] = nat.values
    for period, band in OPEN_SPLIT.items():
        if band is not None:
            out.append(pd.DataFrame({"row": op.index, "band": band, "w": shares[period].values}))
    w = pd.concat(out, ignore_index=True)
    w = w[w.w > 0].groupby(["row", "band"], as_index=False).w.sum()
    return w

def attributes(bgri_paths, cols):
    """Parish sums of BGRI attribute columns, without geometry (fast).

    Field names are matched case-insensitively per file (the Madeira layer spells `SHAPE_Area`, the mainland
    `Shape_Area`), and a field missing from a file is an error, never a silent zero."""
    import pyogrio
    parts = []
    for p in bgri_paths:
        have = {f.upper(): f for f in pyogrio.read_info(p)["fields"]}
        missing = [c for c in cols if c.upper() not in have]
        assert not missing, f"{p}: missing BGRI fields {missing}"
        df = pyogrio.read_dataframe(p, columns=["DTMNFR21"] + [have[c.upper()] for c in cols], read_geometry=False)
        parts.append(df.rename(columns={have[c.upper()]: c for c in cols}))
    d = pd.concat(parts).groupby("DTMNFR21")[cols].sum()
    d.index.name = "code"
    return d

def dwellings_by_band(bgri_paths, col="N_ALOJAMENTOS_FAMILIARES"):
    """Dwellings per parish × construction band, allocated within each BGRI subsection (a small block) in
    proportion to its buildings in each band. An approximation of dwellings by building age without a new table:
    subsections are small, so their buildings are close to uniform. `col`: the dwellings spread (family dwellings by
    default; `N_ALOJAMENTOS_FAM_CLASS_RHABITUAL` for habitual residences, the homes people live in)."""
    import pyogrio
    want = [col, *BANDS]
    parts = []
    for p in bgri_paths:
        have = {f.upper(): f for f in pyogrio.read_info(p)["fields"]}
        missing = [c for c in want if c.upper() not in have]
        assert not missing, f"{p}: missing BGRI fields {missing}"
        df = pyogrio.read_dataframe(p, columns=["DTMNFR21"] + [have[c] for c in want], read_geometry=False)
        parts.append(df.rename(columns={have[c]: c for c in want}))
    sub = pd.concat(parts)
    tot = sub[BANDS].sum(axis=1)
    d = sub[BANDS].div(tot.where(tot > 0), axis=0).mul(sub[col], axis=0).fillna(0).groupby(sub.DTMNFR21).sum()
    d.index.name = "code"
    return d
