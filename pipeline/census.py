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
    "após 2006":         ("após 2006",  "N_EDIFICIOS_CONSTR_2001_2010"),  # open-ended label; see notebook
    "entre 2006 a 2010": ("2006–2010",  "N_EDIFICIOS_CONSTR_2001_2010"),
    "entre 2011 a 2013": ("2011–2013",  "N_EDIFICIOS_CONSTR_2011_2021"),
    "entre 2014 a 2020": ("2014–2020",  "N_EDIFICIOS_CONSTR_2011_2021"),
    "após 2021":         ("após 2021",  None),  # built after the 2021 census: not in the BGRI stock
}
PERIOD_ORDER = [v[0] for v in PERIODS.values()]
