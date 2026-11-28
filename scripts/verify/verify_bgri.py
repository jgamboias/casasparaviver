import sys, sqlite3, pandas as pd
for f in sys.argv[1:]:
    c = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
    print("==", f); print(pd.read_sql("select table_name,data_type,srs_id from gpkg_contents", c).to_string())
    t = pd.read_sql("select table_name from gpkg_contents where data_type='features'", c).table_name[0]
    d = pd.read_sql(f'select * from "{t}"', c).drop(columns=["geom","SHAPE","GEOMETRY"], errors="ignore")
    print(d.shape); print(list(d.columns))
    print("parishes DTMNFR21", d.DTMNFR21.nunique(), "| municipios", d.DTMNFR21.str[:4].nunique(), "| subsections", d.BGRI2021.nunique() if "BGRI2021" in d else "")
    num = d.select_dtypes("number")
    print(num.sum().astype("int64").to_string())
    b=[x for x in d if x.startswith("N_EDIFICIOS_CONSTR")]
    print("sum bands / N_EDIFICIOS_CLASSICOS", round(d[b].sum().sum()/d.N_EDIFICIOS_CLASSICOS.sum(),4))
    a=[x for x in d if x.startswith("N_INDIVIDUOS_") and x[-1] in "4SO"]; print("age bands sum / N_INDIVIDUOS", round(d[[x for x in d if x in ('N_INDIVIDUOS_0A14','N_INDIVIDUOS_15A24','N_INDIVIDUOS_25A64','N_INDIVIDUOS_65_OU_MAIS')]].sum().sum()/d.N_INDIVIDUOS.sum(),4))
    d.groupby("DTMNFR21")[["N_INDIVIDUOS","N_ALOJAMENTOS_FAMILIARES"]].sum().to_csv(sys.argv[0].rsplit('/',2)[0]+f"/bgri_parish_{t}.csv")
