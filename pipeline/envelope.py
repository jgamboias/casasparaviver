"""Per-certificate envelope flags from the SCE residential files.

Filtering rule (verified 2026-11-28): use only the *residential* envelope files, keep rows whose
certificate ID is in `Residenciais - Delhalhe.csv`. The non-residential files' residential rows are
exact duplicates; the residential files also carry ~112k IDs that aren't residential certificates.

Each certificate gets the class of the element covering the largest area (ties -> worst class).
"""
import pandas as pd

WALL_CLASS = {  # solution -> insulated / uninsulated / ambiguous
    "Parede simples ou duplas rebocadas (posterior a 1960)": "ambiguous",
    "Parede simples rebocadas (anteriores a 1960)": "uninsulated",
    "Parede dupla com isolamento térmico no espaço de ar": "insulated",
    "Parede simples com isolamento térmico pelo exterior": "insulated",
    "Parede simples sem isolamento térmico": "uninsulated",
    "Parede dupla sem isolamento térmico": "uninsulated",
    "Parede dupla com isolamento termico pelo exterior": "insulated",
    "Parede simples com isolamento térmico pelo interior": "insulated",
    "Parede simples de alvenaria de pedra e argamassa": "uninsulated",
    "Parede simples de cantaria e de alvenaria aparelhada": "uninsulated",
    "Parede dupla com isolamento termico pelo interior": "insulated",
    "Parede simples de alvenaria composta de tijolo maciço ou perfurado": "uninsulated",
    "Parede simples de alvenaria de pedra seca": "uninsulated",
    "Parede simples de alvenaria moldadas (paredes de taipa)": "uninsulated",
    "Parede simples de alvenaria (paredes de adobe)": "uninsulated",
    "Parede simples de alvenaria de blocos de betão celular autoclavado": "insulated",  # AAC block, insulating material
}
ROOF_CLASS = lambda s: "uninsulated" if "sem isolamento" in s else "insulated"
GLASS_CLASS = lambda s: "single" if "vidro simples" in s else ("other" if s in ("Tijolo de vidro", "Fachada cortina") else "multiple")
RANK = {"uninsulated": 0, "ambiguous": 1, "insulated": 2, "single": 0, "multiple": 1, "other": 2}

def _read(path, cols):
    return pd.read_csv(path, usecols=cols, dtype=str, na_values=["NULL"], keep_default_na=False)

def dominant(df, id_col, cls_col, area_col):
    """Class with the largest summed area per certificate; ties broken toward the worst class."""
    a = df.groupby([id_col, cls_col], observed=True)[area_col].sum().reset_index()
    a["rank"] = a[cls_col].map(RANK)
    a = a.sort_values([id_col, area_col, "rank"], ascending=[True, False, True])
    return a.drop_duplicates(id_col).set_index(id_col)[cls_col]

def certificate_flags(sce_dir, ids: pd.Index) -> pd.DataFrame:
    keep = set(ids)
    w = _read(f"{sce_dir}/Residenciais - Envolventes Paredes.csv", ["Env_ID_Certificado", "Solucao_implementada", "Area_Total_Envolvente"])
    w = w[w.Env_ID_Certificado.isin(keep)].copy()
    unknown = set(w.Solucao_implementada) - set(WALL_CLASS)
    assert not unknown, f"unclassified wall solutions: {unknown}"
    w["cls"] = w.Solucao_implementada.map(WALL_CLASS); w["a"] = w.Area_Total_Envolvente.astype(float).clip(lower=0)
    r = _read(f"{sce_dir}/Residenciais - Envolventes Coberturas.csv", ["Env_ID_Certificado", "Solucao_implementada", "Area_Total_Envolvente"])
    r = r[r.Env_ID_Certificado.isin(keep)].copy()
    r["cls"] = r.Solucao_implementada.map(ROOF_CLASS); r["a"] = r.Area_Total_Envolvente.astype(float).clip(lower=0)
    g = _read(f"{sce_dir}/Residenciais - Envidraçados.csv", ["Env_ID_Certificado", "Tipo de Solução", "Área Total do Vão"])
    g = g[g.Env_ID_Certificado.isin(keep)].copy()
    g["cls"] = g["Tipo de Solução"].map(GLASS_CLASS); g["a"] = g["Área Total do Vão"].astype(float).clip(lower=0)
    single_share = (g.a.where(g.cls == "single", 0).groupby(g.Env_ID_Certificado).sum()
                    / g.groupby("Env_ID_Certificado").a.sum())
    out = pd.DataFrame(index=pd.Index(ids, name="id"))
    out["wall"] = dominant(w, "Env_ID_Certificado", "cls", "a")
    out["roof"] = dominant(r, "Env_ID_Certificado", "cls", "a")
    out["glass"] = dominant(g, "Env_ID_Certificado", "cls", "a")
    out["single_glass_area_share"] = single_share
    out["wall_solution"] = dominant(w.assign(cls=w.Solucao_implementada), "Env_ID_Certificado", "cls", "a")
    return out
