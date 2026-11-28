import sys, glob, pandas as pd
d = pd.concat([pd.read_csv(f, encoding="utf-16", sep=None, engine="python", dtype=str) for f in sorted(glob.glob(sys.argv[1]+"/*.csv"))])
for c in ["Região","Tipo de Doc / Contexto","Tipo de Edifício","Classe Energética"]: print(d[c].value_counts().to_dict())
d["n"]=d["Total de Certificados Emitidos"].astype(int); d["y"]=d["Mês de Emissão"].str[:4]
print("concelhos", d.Concelho.nunique()); print(d.groupby("y").n.sum().to_dict())
h=d[(d["Tipo de Edifício"]=="Habitação")]
print(h.pivot_table(index="y",columns="Tipo de Doc / Contexto",values="n",aggfunc="sum").to_string())
print("months", d["Mês de Emissão"].nunique(), d["Mês de Emissão"].min(), d["Mês de Emissão"].max())
