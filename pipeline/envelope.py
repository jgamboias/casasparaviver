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
def ROOF_CLASS(s):
    assert isinstance(s, str) and s, f"roof row without a solution: {s!r}"
    return "uninsulated" if "sem isolamento" in s else "insulated"

def GLASS_CLASS(s):
    assert isinstance(s, str) and s, f"window row without a solution: {s!r}"
    return "single" if "vidro simples" in s else ("other" if s in ("Tijolo de vidro", "Fachada cortina") else "multiple")
RANK = {"uninsulated": 0, "ambiguous": 1, "insulated": 2, "single": 0, "multiple": 1, "other": 2}

def _read(path, cols):
    return pd.read_csv(path, usecols=cols, dtype=str, na_values=["NULL"], keep_default_na=False)

def dominant(df, id_col, cls_col, area_col):
    """Class with the largest summed area per certificate; ties broken toward the worst class.
    Certificates whose rows all lack an area (sum 0) therefore take the worst class; `zero_area` counts them."""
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
    for name, df in [("wall", w), ("roof", r), ("glass", g)]:
        tot = df.groupby("Env_ID_Certificado").a.sum()
        out[f"{name}_zero_area"] = tot.eq(0).reindex(out.index)  # class decided by the worst-class tie rule only
    return out

ORIENT = {"N": "Área orientada a N", "NE": "Área orientada a NE", "E": "Área orientada a E", "SE": "Área orientada a SE",
          "S": "Área orientada a S", "SO": "Área orientada a SO", "O": "Área orientada a O", "NO": "Área orientada a NO",
          "H": "Área horizontal"}

def glazing_orientation(sce_dir, ids: pd.Index) -> pd.DataFrame:
    """Per certificate: total glazed area (m²) and glazed area by orientation, from the residential window rows.

    `glass_area_oriented` sums the orientation columns; rows with every orientation NULL count toward
    `glass_area` only. `has_orientation` is True when at least one window row of the certificate has an orientation.
    """
    keep = set(ids)
    g = _read(f"{sce_dir}/Residenciais - Envidraçados.csv", ["Env_ID_Certificado", "Área Total do Vão", *ORIENT.values()])
    g = g[g.Env_ID_Certificado.isin(keep)]
    num = pd.DataFrame({k: pd.to_numeric(g[c], errors="coerce") for k, c in ORIENT.items()})
    num["oriented"] = num.notna().any(axis=1)
    num = num.fillna(0).clip(lower=0)
    num["total"] = pd.to_numeric(g["Área Total do Vão"], errors="coerce").fillna(0).clip(lower=0)
    num["id"] = g.Env_ID_Certificado.values
    s = num.groupby("id").agg({**{k: "sum" for k in ORIENT}, "total": "sum", "oriented": "any"})
    out = pd.DataFrame(index=pd.Index(ids, name="id"))
    out["glass_area"] = s.total
    out["has_orientation"] = s.oriented
    for k in ORIENT:
        out[f"glass_{k}"] = s[k]
    out["glass_area_oriented"] = s[list(ORIENT)].sum(axis=1)
    out["glass_sw"] = s.S + s.SO + s.O  # south, south-west, west: the afternoon sun
    # Rows without an orientation still count in glass_area; scale the oriented S/SW/W share up to the total.
    out["glass_sw_scaled"] = (out.glass_sw / out.glass_area_oriented * out.glass_area).where(out.glass_area_oriented > 0)
    return out
