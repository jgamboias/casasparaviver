"""Tables read from the SCE regulation (data/raw/regulation/txt/, made by scripts/download_data.sh).

- `concelho_nuts3`: concelho → NUTS III (Manual SCE, Anexo II, Tabela 116; the 2002 NUTS III, Decreto-Lei 68/2008).
- `summer_solar`: solar energy received June–September per NUTS III and orientation, kWh/m² (Despacho 15793-F/2013,
  Tabela 05; the Manual SCE, Tabela 10, repeats the same values, so one table serves certificates of both regimes).

Both are parsed from the text of the published documents rather than typed in, and checked for completeness.
"""
import re
from pathlib import Path
import pandas as pd
from .parishes import norm_conc

TXT = Path("data/raw/regulation/txt")
ORIENTS = ["H", "N", "NE", "E", "SE", "S", "SO", "O", "NO"]   # SCE window columns: S, SO (south-west), O (west), …

def _nuts_key(s: str) -> str:
    """NUTS III names differ in spacing and prefixes between the two documents ("Dão - Lafões" / "Dão-Lafões",
    "R.A. Madeira" / "RA da Madeira")."""
    s = re.sub(r"\s*-\s*", "-", s.strip())
    return {"R.A. Madeira": "RA da Madeira", "R.A. Açores": "RA dos Açores"}.get(s, s)

def summer_solar(root: Path) -> pd.DataFrame:
    """Index: NUTS III; columns H, N, NE, E, SE, S, SO, O, NO (kWh/m², June–September)."""
    lines = (root / TXT / "despacho_15793-F_2013.txt").read_text().splitlines()
    start = next(i for i, l in enumerate(lines) if "Tabela 05" in l and "arrefecimento" in lines[i + 1])
    rows = {}
    for l in lines[start:]:
        m = re.match(r"^\s*(\D+?)\s{2,}(\d+)\s+(\d+,\d)\s+(-?\d+)\s+" + r"\s+".join([r"(\d+)"] * 9) + r"\s*$", l)
        if m:
            rows[_nuts_key(m.group(1))] = [int(x) for x in m.groups()[4:]]
        if "O Diretor-Geral" in l:
            break
    t = pd.DataFrame.from_dict(rows, orient="index", columns=ORIENTS)
    assert len(t) == 30, f"Tabela 05: {len(t)} NUTS III read, expected 30"
    return t

def concelho_nuts3(root: Path) -> pd.Series:
    """Index: normalised concelho name (pipeline.parishes.norm_conc); value: NUTS III. Azores left out (no SCE data;
    this also removes the Lagoa and Calheta name clashes)."""
    nuts = set(summer_solar(root).index)
    lines = [l.strip() for l in (root / TXT / "manual_sce_consolidado.txt").read_text().splitlines()]
    start = next(i for i, l in enumerate(lines) if re.search(r"Concelho\s+NUTS III", l))
    end = next(i for i in range(start, len(lines)) if lines[i].startswith("22. ANEXO III"))
    rows, i = [], start
    while i < end:
        s = lines[i]
        m = re.match(r"^(\S.*?)\s{2,}(\S.*)$", s)
        if m and _nuts_key(m.group(2)) in nuts:
            rows.append((m.group(1), _nuts_key(m.group(2))))
        elif s and i + 2 < end and _nuts_key(lines[i + 1]) in nuts and not lines[i + 2].startswith("Manual"):
            rows.append((f"{s} {lines[i + 2]}", _nuts_key(lines[i + 1])))   # a name wrapped over two lines
            i += 2
        i += 1
    t = pd.DataFrame(rows, columns=["concelho", "nuts3"])
    assert len(t) == 308, f"Tabela 116: {len(t)} concelhos read, expected 308"
    t = t[t.nuts3 != "RA dos Açores"]
    s = t.assign(k=t.concelho.map(norm_conc)).set_index("k").nuts3
    assert s.index.is_unique, "two concelhos normalise to one name"
    return s
