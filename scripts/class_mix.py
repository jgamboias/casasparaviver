"""Energy classes of the certificates, by município: site/static/data/municipio_classes.csv.

Source: the SCE monthly statistics (data/raw/sce/estatisticas/, UTF-16), one row per month × concelho × document
type × building type × class with the number of certificates issued. Kept, as in Q9 (notebooks/q8_q9_coverage_flow):
housing (Habitação), existing homes (Edifícios Existentes), and only certificates issued from July 2021, when
the current calculation rules start (the 2020 regime, DL 101-D/2020 and Manual SCE; the rules also changed in January
2016 and January 2017; see methods.md, Q9), to the last month published. Classes are scored A+ = 1 … F = 8 (lower is better).

Also writes facts_classes.json (national figures for the page texts) with this build's id.

Columns: mun_code, name, certificates, cls_<class> (count per class: Ap = A+, Bm = B-), good (share A+ to B-),
poor (share E and F), mean_class (average score 1–8).

Run by scripts/build_data.sh after the notebooks (same CASAS_BUILD_ID), or by hand with the build id of the data
it joins: CASAS_BUILD_ID=<manifest build_id> python3 scripts/class_mix.py
"""
import glob, json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pipeline.parishes import norm_conc
from pipeline.contract import BUILD_ID, NOW, update_manifest

OUT = ROOT / "site/static/data"
START = "2021-07"
CLS = ["A+", "A", "B", "B-", "C", "D", "E", "F"]
COL = {c: "cls_" + c.replace("+", "p").replace("-", "m") for c in CLS}

files = sorted(glob.glob(str(ROOT / "data/raw/sce/estatisticas/*.csv")))
st = pd.concat([pd.read_csv(f, encoding="utf-16", dtype=str) for f in files])
st = st.rename(columns={"Mês de Emissão": "month", "Concelho": "concelho", "Tipo de Doc / Contexto": "doc",
                        "Tipo de Edifício": "use", "Classe Energética": "cls", "Total de Certificados Emitidos": "n"})
st["n"] = pd.to_numeric(st.n)
assert st.cls.isin(CLS).all(), st.cls.unique()
ex = st[(st.use == "Habitação") & (st.doc == "Edifícios Existentes") & (st.month >= START)]
end = ex.month.max()

# Concelho names → município codes, through the names in the parish map (one name per município).
topo = json.loads((OUT / "parishes.topo.json").read_text())
mun = {}
for g in topo["objects"]["parishes"]["geometries"]:
    p = g["properties"]
    mun.setdefault(p["code"][:4], p["mun"])
by_name = {}
for code, name in mun.items():
    k = norm_conc(name)
    assert k not in by_name, f"two municípios normalise to {k}"
    by_name[k] = code
ex = ex.assign(mun_code=ex.concelho.map(lambda c: by_name.get(norm_conc(c))))
unmatched = sorted(ex[ex.mun_code.isna()].concelho.unique())
assert not unmatched, f"concelhos without a município: {unmatched}"

t = ex.pivot_table(index="mun_code", columns="cls", values="n", aggfunc="sum").reindex(index=sorted(mun), columns=CLS).fillna(0).astype(int)
out = t.rename(columns=COL)
out.insert(0, "certificates", t.sum(axis=1))
out.insert(0, "name", out.index.map(mun))
share = t.div(t.sum(axis=1), axis=0)
out["good"] = share[["A+", "A", "B", "B-"]].sum(axis=1).round(4)
out["poor"] = share[["E", "F"]].sum(axis=1).round(4)
out["mean_class"] = ((t * range(1, 9)).sum(axis=1) / t.sum(axis=1)).round(3)
out.index.name = "mun_code"
dest = OUT / "municipio_classes.csv"
out.reset_index().to_csv(dest, index=False)

nat = t.sum()
facts = {
    "built": NOW(), "build_id": BUILD_ID, "script": "scripts/class_mix.py",
    "from": START, "to": end, "certificates": int(nat.sum()), "municipios": int(len(out)),
    "good": round(float(nat[["A+", "A", "B", "B-"]].sum() / nat.sum()), 4),
    "poor": round(float(nat[["E", "F"]].sum() / nat.sum()), 4),
    "mean_class": round(float((nat * range(1, 9)).sum() / nat.sum()), 2),
    "mun_poor_min": float(out.poor.min()), "mun_poor_max": float(out.poor.max()),
    "mun_min_certificates": int(out.certificates.min()),
    **{"n_" + COL[c][4:]: int(nat[c]) for c in CLS},
}
fdest = OUT / "facts_classes.json"
fdest.write_text(json.dumps(facts, indent=1, ensure_ascii=False))

print(f"{START} to {end}: {int(t.values.sum()):,} certificates in {(out.certificates > 0).sum()} of {len(out)} municípios "
      f"(fewest {out.certificates.min():,}); national mean class {(t.sum() * range(1, 9)).sum() / t.values.sum():.2f}")
update_manifest(ROOT, OUT, "class_mix", inputs=[Path(f) for f in files], outputs=[dest, fdest],
                period={"from": START, "to": end})
