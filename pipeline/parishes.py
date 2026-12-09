"""Match SCE free-text (concelho, freguesia) names to INE 2013 parish codes (DTMNFR, 6 digits).

Strategy, in order (first hit wins):
  1. exact      normalised (concelho, freguesia) equals an INE 2013 parish
  2. component  SCE name equals one component of an INE union ("A e B", "A, B e C") -> the union
  3. prefix     SCE name is a truncation (>= 8 chars) of exactly one INE parish in the concelho
  4. multi      SCE name lists several old parishes ("A, B, S.C"); every component that resolves
                points to the same 2013 parish (at least one must resolve)
  5. fuzzy      difflib ratio >= 0.88 to exactly one best INE parish in the concelho
Before all of these, `manual`: pairs listed in pipeline/crosswalk_manual.csv (pre-2013 names the rules miss).
Anything else stays unmatched (code = None).
"""
import json, re, unicodedata, difflib
from pathlib import Path
import pandas as pd

def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
    s = re.sub(r"\bN\.\s*S(RA)?\.\s*", "NOSSA SENHORA ", s)
    s = re.sub(r"\bS\.\s*", "SAO ", s)
    s = re.sub(r"\bSTA\.?\s+", "SANTA ", s); s = re.sub(r"\bSTO\.?\s+", "SANTO ", s)
    s = re.sub(r"^UNIAO (DAS|DE) FREGUESIAS (DE|DO|DA|DOS|DAS)?\s*", "", s)
    return re.sub(r"[^A-Z]", "", s)

def _components(name: str) -> list[str]:
    n = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().upper()
    n = re.sub(r"^UNIAO (DAS|DE) FREGUESIAS (DE|DO|DA|DOS|DAS)?\s*", "", n)
    n = re.sub(r"\(.*?\)", lambda m: " " + m.group(0)[1:-1] + " ", n)  # "X (A E B)" -> parts too
    parts = re.split(r",|\bE\b", n)
    return [norm(p) for p in parts if len(norm(p)) >= 3]

def norm_conc(s: str) -> str:
    """Concelho names: drop parenthetical qualifiers ("LAGOA (ALGARVE)", "Calheta (R.A.M.)")."""
    return norm(re.sub(r"\(.*?\)", "", str(s)))

def ine_parishes(ine_0011500: Path) -> pd.DataFrame:
    j = json.load(open(ine_0011500))[0]
    d = pd.DataFrame(j["Dados"]["2021"]); d = d[d.dim_3 == "T"]
    mun = d[d.geocod.str.len() == 4].set_index("geocod").geodsg
    p = d[d.geocod.str.len() == 6][["geocod", "geodsg"]].rename(columns={"geocod": "code", "geodsg": "name"})
    p["mun_code"] = p.code.str[:4]; p["mun_name"] = p.mun_code.map(mun)
    p = p[~p.code.str.startswith("4")]  # Azores: not in SCE; removes Lagoa/Calheta name clashes
    p["c"] = p.mun_name.map(norm_conc); p["f"] = p.name.map(norm)
    return p.reset_index(drop=True)

MANUAL = Path(__file__).resolve().parent / "crosswalk_manual.csv"

def manual_crosswalk() -> dict:
    m = pd.read_csv(MANUAL, dtype=str, comment=None).query("Concelho != '#'")
    return {(r.Concelho, r.Freguesia_Fiscal): r.code for r in m.itertuples()}

def build_crosswalk(sce_pairs: pd.DataFrame, ine: pd.DataFrame) -> pd.DataFrame:
    """sce_pairs: unique rows of Distrito, Concelho, Freguesia_Fiscal (+ n). Returns one row per pair."""
    manual = manual_crosswalk()
    bad = set(manual.values()) - set(ine.code)
    assert not bad, f"crosswalk_manual.csv: codes not in the INE 2013 list: {bad}"
    exact = {(r.c, r.f): r.code for r in ine.itertuples()}
    comp, by_conc = {}, {}
    for r in ine.itertuples():
        by_conc.setdefault(r.c, []).append((r.f, r.code))
        for part in _components(r.name):
            comp.setdefault((r.c, part), set()).add(r.code)
    out = []
    for r in sce_pairs.itertuples():
        c = norm_conc(r.Concelho)
        f = norm(r.Freguesia_Fiscal) if isinstance(r.Freguesia_Fiscal, str) else ""
        code, how = None, "unmatched"
        if (r.Concelho, r.Freguesia_Fiscal) in manual: code, how = manual[(r.Concelho, r.Freguesia_Fiscal)], "manual"
        elif not f: how = "no_name"
        elif (c, f) in exact: code, how = exact[(c, f)], "exact"
        elif len(comp.get((c, f), ())) == 1: code, how = next(iter(comp[(c, f)])), "component"
        else:
            cands = by_conc.get(c, [])
            pref = [k for n, k in cands if len(f) >= 8 and n.startswith(f)]
            hits = set()
            for part in _components(r.Freguesia_Fiscal):
                hits |= {exact[(c, part)]} if (c, part) in exact else comp.get((c, part), set())
            if len(pref) == 1: code, how = pref[0], "prefix"
            elif len(hits) == 1: code, how = next(iter(hits)), "multi"
            elif cands:
                sc = sorted(((difflib.SequenceMatcher(None, f, n).ratio(), k) for n, k in cands), reverse=True)
                if sc[0][0] >= 0.88 and (len(sc) == 1 or sc[1][0] < sc[0][0] - 0.03):
                    code, how = sc[0][1], "fuzzy"
        out.append((r.Distrito, r.Concelho, r.Freguesia_Fiscal, code, how))
    return pd.DataFrame(out, columns=["Distrito", "Concelho", "Freguesia_Fiscal", "code", "match"])

def ine_values(path: Path, year: str | None = None) -> pd.DataFrame:
    """INE json_indicador file -> long table: code (6-digit parish code, or 4-digit município), dim_3, value.
    Parish geocodes come plain (6 digits) or with a NUTS prefix (9 characters); both reduce to the last 6."""
    j = json.load(open(path))[0]["Dados"]
    d = pd.DataFrame(j[year or next(iter(j))])
    d["value"] = pd.to_numeric(d["valor"], errors="coerce")
    n = d.geocod.str.len()
    d["level"] = n.map({6: "parish", 9: "parish", 4: "mun", 7: "mun"}).fillna("other")
    d["code"] = d.geocod.where(~n.isin([9, 7]), d.geocod.str[3:])
    return d
