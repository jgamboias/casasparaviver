import sys, json, re, unicodedata, pandas as pd
det_f, ine_f, cons_f = sys.argv[1:4]
def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii","ignore").decode().upper()
    s = re.sub(r"\bS\.\s*", "SAO ", s); s = re.sub(r"^UNIAO DAS FREGUESIAS DE\s+|^UNIAO DE FREGUESIAS DE\s+", "", s)
    return re.sub(r"[^A-Z]", "", s)
j = json.load(open(ine_f))[0]; r = pd.DataFrame(j["Dados"]["2021"]); r = r[r.dim_3=="T"]
r["mun"]=r.geocod.str[:4]
# municipality names from 4-digit codes in same file
mun = pd.DataFrame(j["Dados"]["2021"]); mun=mun[(mun.dim_3=="T")&(mun.geocod.str.len()==4)].set_index("geocod").geodsg
par = r[r.geocod.str.len()==6].copy(); par["conc"]=par.mun.map(mun).map(norm); par["fr"]=par.geodsg.map(norm)
print("INE parishes", len(par), "municipality names found", par.conc.notna().mean())
key=set(zip(par.conc,par.fr))
det = pd.read_csv(det_f, usecols=["Distrito","Concelho","Freguesia_Fiscal"], dtype=str)
det["k"]=list(zip(det.Concelho.map(norm), det.Freguesia_Fiscal.map(norm)))
det["ok"]=det.k.isin(key); mainland = det.Distrito!="FUNCHAL"
print("exact match share, mainland", round(det[mainland].ok.mean(),3), "| Madeira", round(det[~mainland].ok.mean(),3))
print("concelho names not found in INE:", sorted(set(det.Concelho.map(norm))-set(par.conc))[:20])
c = pd.read_excel(cons_f, sheet_name="Tipologia"); print("consumo Tipologia rows", len(c)); print(c.Tipologia.value_counts().head(8).to_dict())
