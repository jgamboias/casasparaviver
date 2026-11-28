import sys, pandas as pd, numpy as np
D = sys.argv[1]
R = lambda n: pd.read_csv(f"{D}/{n}", dtype=str, na_values=['NULL'], keep_default_na=False, low_memory=False)
det = R("Residenciais - Delhalhe.csv"); ndet = R("Não Residenciais - Detalhe.csv")
print("res detail rows", len(det), "unique ids", det.Det_ID_Certificado.nunique())
print("nonres detail rows", len(ndet), "unique", ndet.Det_ID_Certificado.nunique(),
      "overlap res/nonres ids", len(set(det.Det_ID_Certificado)&set(ndet.Det_ID_Certificado)))
print(det.Distrito.value_counts().to_string())
print(det["Período_Construcao_Geral"].value_counts(dropna=False).to_string())
print(det.Tipo_Edificio.value_counts(dropna=False).to_string())
print(det["Zona Climática de Inverno"].value_counts(dropna=False).to_string())
print(det["Zona Climática de Verão"].value_counts(dropna=False).to_string())
print("pisos", det["Nr de pisos"].describe().to_string())
print("distinct concelho/freguesia pairs", det[["Concelho","Freguesia_Fiscal"]].drop_duplicates().shape[0],
      "null freguesia", det.Freguesia_Fiscal.isna().sum())
ids = set(det.Det_ID_Certificado); nids=set(ndet.Det_ID_Certificado)
for el in ["Envolventes Paredes","Envolventes Coberturas","Envolventes Pavimentos","Envidraçados"]:
    r = R(f"Residenciais - {el}.csv"); n = R(f"Não Residenciais - {el}{' ' if el=='Envidraçados' else ''}.csv")
    ri=set(r.Env_ID_Certificado); ni=set(n.Env_ID_Certificado)
    print(f"\n== {el}: res rows {len(r)}, ids {len(ri)}, ids in res detail {len(ri&ids)} ({len(ri&ids)/len(ids):.1%} coverage), "
          f"ids not in res detail {len(ri-ids)} (of which in nonres detail {len((ri-ids)&nids)})")
    print(f"   nonres rows {len(n)}, ids {len(ni)}, in nonres detail {len(ni&nids)}, in res detail {len(ni&ids)}; identical frames: {r.shape==n.shape and r.equals(n)}")
    sc = "Solucao_implementada" if "Solucao_implementada" in r else "Tipo de Solução"
    rr = r[r.Env_ID_Certificado.isin(ids)]
    print("   rows restricted to res detail:", len(rr)); print(rr[sc].value_counts(dropna=False).to_string())
    if el=="Envidraçados":
        print(rr["Solução implementada"].value_counts(dropna=False).to_string())
        oc=[c for c in rr if c.startswith("Área orientada") or c=="Área horizontal"]
        print("   all orientation null share", rr[oc].isna().all(1).mean().round(4))
        a=rr[oc].astype(float).sum(1); t=rr["Área Total do Vão"].astype(float)
    else:
        print("   area", rr.Area_Total_Envolvente.astype(float).describe().round(1).to_dict())
    # zone consistency with detail
    m = rr.merge(det[["Det_ID_Certificado","Zona Climática de Inverno"]], left_on="Env_ID_Certificado", right_on="Det_ID_Certificado", suffixes=("","_d"))
    print("   winter zone agrees with detail:", (m["Zona Climática de Inverno"]==m["Zona Climática de Inverno_d"]).mean().round(4))
# roof coverage by building type / floors
c = R("Residenciais - Envolventes Coberturas.csv"); w = R("Residenciais - Envidraçados.csv")
det["has_roof"]=det.Det_ID_Certificado.isin(set(c.Env_ID_Certificado)); det["has_win"]=det.Det_ID_Certificado.isin(set(w.Env_ID_Certificado))
print("\nroof/window coverage by Tipo_Edificio\n", det.groupby("Tipo_Edificio")[["has_roof","has_win"]].mean().round(3).to_string())
print("window coverage by distrito\n", det.groupby("Distrito").has_win.mean().round(3).sort_values().to_string())
print("window coverage by period\n", det.groupby("Período_Construcao_Geral").has_win.mean().round(3).to_string())
