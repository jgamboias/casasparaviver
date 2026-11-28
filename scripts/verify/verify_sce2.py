import sys, pandas as pd
D = sys.argv[1]
R = lambda n: pd.read_csv(f"{D}/{n}", dtype=str, na_values=['NULL'], keep_default_na=False, low_memory=False)
det = R("Residenciais - Delhalhe.csv"); ids=set(det.Det_ID_Certificado)
for el in ["Envolventes Paredes","Envolventes Coberturas","Envidraçados"]:
    r = R(f"Residenciais - {el}.csv"); n = R(f"Não Residenciais - {el}{' ' if el=='Envidraçados' else ''}.csv")
    nr = n[n.Env_ID_Certificado.isin(ids)]
    rids=set(r.Env_ID_Certificado); nrids=set(nr.Env_ID_Certificado)
    full = pd.concat([r,nr]); dup = full.duplicated(keep=False)
    print(f"{el}: nonres-file rows w/ res IDs {len(nr)}; of those IDs also in res file {len(nrids&rids)}/{len(nrids)}; "
          f"nonres-file rows that exactly duplicate a res-file row {nr.merge(r.drop_duplicates(),how='inner').shape[0]}")
    print("   coverage of res detail: res file", round(len(rids&ids)/len(ids),3), " res+nonres files", round(len((rids|nrids)&ids)/len(ids),3))
    print("   within res file exact duplicate rows:", r.duplicated().sum())
    if el=="Envidraçados":
        oc=[c for c in r if c.startswith("Área orientada") or c=="Área horizontal"]
        a=r[oc].astype(float).sum(1); t=r["Área Total do Vão"].astype(float); q=(a/t)[a>0]
        print("   orient sum/total median", round(q.median(),3), "within 2%", round((q.sub(1).abs()<.02).mean(),3))
    else:
        x=r.Area_Total_Envolvente.astype(float); print("   negative areas", (x<0).sum(), "zero", (x==0).sum())
c=R("Residenciais - Envolventes Coberturas.csv"); w=R("Residenciais - Envidraçados.csv")
det["has_roof"]=det.Det_ID_Certificado.isin(set(c.Env_ID_Certificado)); det["has_win"]=det.Det_ID_Certificado.isin(set(w.Env_ID_Certificado))
print(det.groupby("Tipo_Edificio")[["has_roof","has_win"]].mean().round(3).to_string())
print(det.groupby("Distrito").has_win.mean().round(3).sort_values().to_string())
print(det.groupby("Período_Construcao_Geral").has_win.mean().round(3).to_string())
print("pisos values", sorted(det["Nr de pisos"].unique(), key=lambda s:(len(s),s))[:90])
print("missing freguesia by distrito", det[det.Freguesia_Fiscal.isna()].Distrito.value_counts().to_dict())
