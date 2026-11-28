import sys, json, pandas as pd
bg = pd.concat([pd.read_csv(f, dtype=str) for f in sys.argv[2:]]).DTMNFR21
bg=set(bg)
for f in sorted(__import__('glob').glob(sys.argv[1]+"/ind_*.json")):
    j = json.load(open(f))[0]
    print("==", j["IndicadorCod"], j["IndicadorDsg"][:160]); print("   updated", j["DataUltimoAtualizacao"], "years", list(j["Dados"].keys()))
    rows=[dict(ano=y, **r) for y,v in j["Dados"].items() for r in v]; d=pd.DataFrame(rows)
    dims=[c for c in d if c.startswith("dim_")]
    print("   cols", list(d.columns)); 
    for c in dims: print("  ",c, d[c].value_counts().head(12).to_dict())
    d["code"]=d.geocod.str[-6:]; par=d[d.geocod.str.len()>=6]
    y=par[par.ano==max(j["Dados"])]
    codes=set(y[y.geocod.str.len().isin([6,9])].code)
    print("   latest-year geocode lengths", y.geocod.str.len().value_counts().to_dict())
    print("   parish codes latest year", len(codes), "| match BGRI", len(codes&bg), "| BGRI not in INE", len(bg-codes))
    v=y.valor
    print("   null/withheld valor", v.isna().sum(), "of", len(v), "| sinal_conv", y.get("sinal_conv", pd.Series(dtype=str)).value_counts().to_dict())
