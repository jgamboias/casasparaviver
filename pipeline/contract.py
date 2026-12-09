"""Shared bookkeeping for the data contract written by the notebooks.

Every notebook run belongs to one build. `scripts/build_data.sh` sets CASAS_BUILD_ID and runs the notebooks in
order (q1_q2 → q3_q5 → q6_q7 → q8_q9); a notebook run by hand gets its own id. Each notebook:
- stamps its facts file with `build_id` and `built`;
- checks that the contract files it reads come from the same build (`require_same_build`), so a later notebook
  can't silently read a stale output of an earlier one;
- merges its entry into `manifest.json` (`update_manifest`) with the md5 of its inputs and outputs.
"""
import datetime as dt, json, os, time, warnings
from pathlib import Path
from .certificates import md5

SCE_RELEASE = "2026-02-10"   # date of the ADENE certificate file (Características_Edificios_Portugal)
BUILD_ID = os.environ.get("CASAS_BUILD_ID") or dt.datetime.now().strftime("%Y%m%dT%H%M%S")
SCRIPTED = "CASAS_BUILD_ID" in os.environ
NOW = lambda: dt.datetime.now().isoformat(timespec="seconds")
START = time.time()          # this kernel's start: one notebook run

def written(*paths: Path) -> list[Path]:
    """Every file under `paths` (files or directories) written since this notebook run started: the run's outputs,
    taken from what is actually on disk rather than from a hand-kept list."""
    out = []
    for p in map(Path, paths):
        for f in ([p] if p.is_file() else sorted(p.rglob("*"))):
            if f.is_file() and f.stat().st_mtime >= START - 1:
                out.append(f)
    return out

def require_same_build(out: Path, facts_files: list[str]):
    """Earlier notebooks' facts must carry this build's id (strict in a scripted build, a warning by hand)."""
    for f in facts_files:
        got = json.loads((out / f).read_text()).get("build_id")
        if got != BUILD_ID:
            msg = f"{f} comes from build {got}, this run is {BUILD_ID}: rerun the earlier notebooks (scripts/build_data.sh)"
            if SCRIPTED:
                raise AssertionError(msg)
            warnings.warn(msg)

def update_manifest(root: Path, out: Path, notebook: str, inputs: list[Path], outputs: list[Path], **extra):
    from .certificates import inputs as cache_inputs
    path = out / "manifest.json"
    old = json.loads(path.read_text()) if path.exists() else {}
    m = {"notebooks": old.get("notebooks", {})}          # top level rebuilt each time: no stale keys survive
    extra.setdefault("certificates_cache", cache_inputs(root))   # every input and module behind the shared table
    m["notebooks"][notebook] = {
        "built": NOW(), "build_id": BUILD_ID,
        "inputs": {str(Path(p).relative_to(root)): md5(Path(p)) for p in inputs},
        "outputs": {str(Path(p).relative_to(root)): md5(Path(p)) for p in outputs}, **extra}
    runs = m["notebooks"].values()
    m["built"] = max(r["built"] for r in runs)        # newest notebook run (the site footer's date)
    m["build_id"] = BUILD_ID if all(r["build_id"] == BUILD_ID for r in runs) else "mixed"
    m["sce_release"] = SCE_RELEASE
    path.write_text(json.dumps(m, indent=1, ensure_ascii=False))
