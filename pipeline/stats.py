"""Small statistics helpers in plain numpy/pandas (scipy and statsmodels are not installed in the venv).

- `beta_ppf`: Beta quantiles by bisection on the regularised incomplete beta (continued fraction, as in
  Numerical Recipes `betacf`). Accurate to ~1e-7, enough for 95% intervals.
- `eb_shares`: empirical-Bayes beta-binomial shrinkage of parish shares toward their município (whole distrito for
  municípios with fewer than 3 parishes), with one pooled intra-class correlation per indicator and 95% intervals that
  include the uncertainty in that correlation and in the município means; `fallback_group`, `eb_calibration`.
- `wilson`: Wilson score interval.
- `ols`: (weighted) least squares with classical, HC1 and cluster-robust standard errors.
- `rho`, `wrho`: Spearman rank correlation, unweighted and weighted.
- `bootstrap`: seeded resampling of rows (parishes) for any statistic.
- `log_sensitivity`: the shared sensitivity table (`figures/sensitivity.csv`), one notebook's rows replaced per run.
"""
from math import lgamma
import numpy as np
import pandas as pd


# ---- Beta distribution -------------------------------------------------------------------------------------
def _betacf(a, b, x, iters=200, eps=3e-14):
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = np.ones_like(x)
    d = 1.0 - qab * x / qap
    d = np.where(np.abs(d) < 1e-300, 1e-300, d); d = 1.0 / d
    h = d.copy()
    for m in range(1, iters + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d; d = np.where(np.abs(d) < 1e-300, 1e-300, d)
        c = 1.0 + aa / c; c = np.where(np.abs(c) < 1e-300, 1e-300, c)
        d = 1.0 / d; h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d; d = np.where(np.abs(d) < 1e-300, 1e-300, d)
        c = 1.0 + aa / c; c = np.where(np.abs(c) < 1e-300, 1e-300, c)
        d = 1.0 / d; delta = d * c; h *= delta
        if np.all(np.abs(delta - 1.0) < eps):
            break
    return h

def betainc(a, b, x):
    """Regularised incomplete beta I_x(a, b), vectorised."""
    a, b, x = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float), np.clip(np.asarray(x, float), 0, 1))
    lg = np.vectorize(lgamma)
    with np.errstate(divide="ignore", invalid="ignore"):
        lbt = lg(a + b) - lg(a) - lg(b) + a * np.log(np.where(x > 0, x, 1)) + b * np.log(np.where(x < 1, 1 - x, 1))
        bt = np.exp(lbt)
        direct = x < (a + 1) / (a + b + 2)
        out = np.where(direct, bt * _betacf(a, b, x) / a, 1 - bt * _betacf(b, a, 1 - x) / b)
    return np.where(x <= 0, 0.0, np.where(x >= 1, 1.0, out))

def beta_ppf(q, a, b, iters=60):
    a, b = np.asarray(a, float), np.asarray(b, float)
    lo, hi = np.zeros(np.broadcast(a, b).shape), np.ones(np.broadcast(a, b).shape)
    for _ in range(iters):
        mid = (lo + hi) / 2
        below = betainc(a, b, mid) < q
        lo, hi = np.where(below, mid, lo), np.where(below, hi, mid)
    return (lo + hi) / 2


# ---- shares ------------------------------------------------------------------------------------------------
def wilson(k, n, z=1.96):
    k, n = np.asarray(k, float), np.asarray(n, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        p = k / n; den = 1 + z * z / n
        c = (p + z * z / (2 * n)) / den
        h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h

def _group_stats(k, n, group):
    """Per-group sufficient statistics for `pooled_icc`: G, Σk, Σn, Σk²/n, Σn² (parishes with n > 0)."""
    x = pd.DataFrame({"k": np.asarray(k, float), "n": np.asarray(n, float), "g": np.asarray(group)})
    x = x[x.n > 0].assign(k2n=lambda d: d.k ** 2 / d.n, n2=lambda d: d.n ** 2)
    return x.groupby("g").agg(G=("k", "size"), K=("k", "sum"), N=("n", "sum"), K2N=("k2n", "sum"), N2=("n2", "sum"))

def _icc_from_stats(st):
    st = st[(st.G >= 2) & (st.N > 0)]
    mu = st.K / st.N
    st = st[(mu > 0) & (mu < 1)]; mu = st.K / st.N
    ss = st.K2N - st.K ** 2 / st.N                      # Σ n (p − μ)² within each group
    num = (ss - (st.G - 1) * mu * (1 - mu)).sum()
    den = (mu * (1 - mu) * (st.N - st.N2 / st.N)).sum()
    return float(np.clip(num / den, 1e-3, 0.5)) if den > 0 else 0.05

def pooled_icc(k, n, group):
    """Pooled method-of-moments (ANOVA-type) estimate of the intra-class correlation ρ of a beta-binomial, from
    the spread of parish shares around their own group's mean, summed over all groups with ≥ 2 parishes:
    E[Σ n(p − μ)²] = μ(1 − μ)[(G − 1) + ρ(Σn − Σn²/Σn)]. Floored at 1e-3."""
    return _icc_from_stats(_group_stats(k, n, group))

def eb_shares(k: pd.Series, n: pd.Series, group: pd.Series, fallback: pd.Series, min_parishes=3, ci=True,
              reps=100, draws=50, seed=20261129):
    """Beta-binomial shrinkage of k/n toward the parish's município mean.

    - Prior mean μ: the município's pooled share (Σk/Σn over its parishes); for municípios with fewer than
      `min_parishes` parishes with n > 0, the pooled share of the **whole distrito** (`fallback`). A prior is never
      centred on the parish's own share.
    - Prior strength M = (1 − ρ)/ρ with one ρ per indicator, from the pooled moment estimator over all municípios
      (`pooled_icc`), floored at 1e-3 (M ≤ 999). Estimating ρ per município from 3–10 parishes is too noisy: it hit
      the floor and claimed false precision.
    - Interval: 95% of the posterior *mixed over the uncertainty in ρ and in μ*: in each of `reps` resamples, ρ is
      re-estimated on a cluster bootstrap of municípios, and μ on a resample of parishes within each município (and,
      through them, within each fallback group); `draws` beta draws are taken per resample (seeded).
    `fallback`: use `fallback_group` (the distrito, with Porto Santo merged into Madeira); where that group too has
    fewer than `min_parishes` parishes with n > 0, the prior mean is the national pooled share.
    Returns eb (posterior mean at the estimated ρ and μ), lo, hi, prior_m, and the estimate in `.attrs["rho"]`."""
    d = pd.DataFrame({"k": k.astype(float), "n": n.astype(float), "g": group, "f": fallback}).dropna(subset=["k", "n"])
    d = d[d.n > 0]
    size = d.groupby("g").size()
    small = d.g.map(size) < min_parishes
    mu_m = d.groupby("g").k.sum() / d.groupby("g").n.sum()
    mu_f = d.groupby("f").k.sum() / d.groupby("f").n.sum()
    mu = np.where(small, d.f.map(mu_f), d.g.map(mu_m)).astype(float)
    fsize = d.groupby("f").size()
    # a fallback group that is itself too small (e.g. an indicator with cases in only 1–2 parishes of a distrito) falls
    # back to the national pooled share, so a prior is never the parish's own share
    tiny = (small & (d.f.map(fsize) < min_parishes)).values
    mu = np.clip(np.where(tiny, d.k.sum() / d.n.sum(), mu), 1e-4, 1 - 1e-4)
    r = pooled_icc(d.k, d.n, d.g)
    M = (1 - r) / r
    a, b = d.k.values + mu * M, d.n.values - d.k.values + (1 - mu) * M
    out = pd.DataFrame(index=k.index)
    out["eb"] = pd.Series(a / (a + b), index=d.index).reindex(k.index)
    out["prior_m"] = pd.Series(M, index=d.index).reindex(k.index)
    if ci:
        rng = np.random.default_rng(seed)
        st = _group_stats(d.k, d.n, d.g)
        rs = [_icc_from_stats(st.iloc[rng.integers(0, len(st), len(st))]) for _ in range(reps)]   # resample municípios
        # μ uncertainty: resample parishes with replacement within each município (slot j of group g draws a parish of g)
        gi, fi = pd.factorize(d.g)[0], pd.factorize(d.f)[0]
        order = np.argsort(gi, kind="stable"); gs = gi[order]
        size_g = np.bincount(gi); start = np.concatenate([[0], np.cumsum(size_g)[:-1]])
        kv, nv, small_v = d.k.values, d.n.values, small.values
        G_ = np.where(small_v, d.f.map(fsize).values, size_g[gi]).astype(float)
        infl = np.sqrt(G_ / np.maximum(G_ - 1, 1))
        samples = []
        for r_ in rs:
            M_ = (1 - r_) / r_
            pick = order[start[gs] + (rng.random(len(gs)) * size_g[gs]).astype(int)]
            Kg, Ng = np.bincount(gs, kv[pick]), np.bincount(gs, nv[pick])
            Kf, Nf = np.bincount(fi[pick], kv[pick], fi.max() + 1), np.bincount(fi[pick], nv[pick], fi.max() + 1)
            with np.errstate(divide="ignore", invalid="ignore"):
                mu_ = np.where(small_v, (Kf / Nf)[fi], (Kg / Ng)[gi])
            mu_ = np.where(np.isfinite(mu_) & ~tiny, mu_, mu)
            mu_ = np.clip(mu + infl * (mu_ - mu), 1e-4, 1 - 1e-4)   # undo the bootstrap's (G − 1)/G variance shrink
            a_, b_ = kv + mu_ * M_, nv - kv + (1 - mu_) * M_
            samples.append(rng.beta(a_[:, None], b_[:, None], size=(len(d), draws)).astype(np.float32))
        S = np.concatenate(samples, axis=1)
        lo, hi = np.percentile(S, [2.5, 97.5], axis=1)
        out["lo"] = pd.Series(lo, index=d.index).reindex(k.index)
        out["hi"] = pd.Series(hi, index=d.index).reindex(k.index)
        out.attrs["rho_boot"] = (float(np.percentile(rs, 2.5)), float(np.percentile(rs, 97.5)))
    out.attrs["rho"] = r
    return out


def fallback_group(codes: pd.Series) -> pd.Series:
    """Fallback prior group for `eb_shares`: the distrito (first two digits of the parish code), with Porto Santo
    (distrito 32, a single parish) merged into Madeira (31), so no prior is ever the parish itself."""
    return pd.Series(codes, index=getattr(codes, "index", None)).astype(str).str[:2].replace({"32": "31"})

def eb_calibration(n: pd.Series, group: pd.Series, fallback: pd.Series, rho_, mu_group=None, reps=5, min_n=15,
                   seed=20261130):
    """Coverage of the `eb_shares` 95% intervals on data simulated with the real parish sizes and grouping: true
    shares p ~ Beta(μ_g M, (1 − μ_g) M) with M = (1 − ρ)/ρ, k ~ Binomial(n, p), refitted with `eb_shares`.
    `mu_group`: true município means (Series by group); None draws them from Beta(2, 14) (a low-share indicator).
    Returns the mean coverage over `reps` by condition (parishes with n ≥ min_n)."""
    rng = np.random.default_rng(seed)
    n = n.fillna(0).astype(float); M = (1 - rho_) / rho_
    tot = n.groupby(group).transform("sum")
    rows = []
    for _ in range(reps):
        mg = mu_group if mu_group is not None else pd.Series(rng.beta(2, 14, group.nunique()), index=group.unique())
        m = np.clip(group.map(mg).astype(float).fillna(float(np.nanmean(mg))).values, 1e-3, 1 - 1e-3)
        p = rng.beta(m * M, (1 - m) * M)
        k = pd.Series(rng.binomial(n.astype(int).values, p), index=n.index).astype(float)
        e = eb_shares(k, n, group, fallback, seed=int(rng.integers(1 << 31)))
        cov = pd.Series((e.lo.values <= p + 1e-9) & (p <= e.hi.values + 1e-9), index=n.index)
        s = n >= min_n
        rows.append({"overall": cov[s].mean(), "n 15–29": cov[s & (n < 30)].mean(), "n 30–149": cov[(n >= 30) & (n < 150)].mean(),
                     "n ≥ 150": cov[n >= 150].mean(), "true share < 3%": cov[s & (p < 0.03)].mean(),
                     "município total n < 200": cov[s & (tot < 200)].mean()})
    return pd.DataFrame(rows).mean()


# ---- correlation, regression, resampling -------------------------------------------------------------------
def rho(a, b):
    """Spearman rank correlation, pairwise complete."""
    d = pd.concat([pd.Series(a), pd.Series(b)], axis=1).dropna()
    return d.iloc[:, 0].rank().corr(d.iloc[:, 1].rank())

def wrho(a, b, w):
    """Weighted Spearman: weighted Pearson of the (unweighted) ranks."""
    d = pd.concat([pd.Series(a), pd.Series(b), pd.Series(w)], axis=1).dropna()
    r1, r2, ww = d.iloc[:, 0].rank(), d.iloc[:, 1].rank(), d.iloc[:, 2]
    m1, m2 = np.average(r1, weights=ww), np.average(r2, weights=ww)
    return np.average((r1 - m1) * (r2 - m2), weights=ww) / np.sqrt(np.average((r1 - m1) ** 2, weights=ww) * np.average((r2 - m2) ** 2, weights=ww))

def ols(y, X, w=None, cluster=None):
    """Least squares of y on X (DataFrame, include a 'const' column). w: analytic weights. Returns a DataFrame
    with coef, se (classical), se_hc1, se_cluster (if cluster given) and the weighted R²."""
    y = np.asarray(y, float); Xv = np.asarray(X, float)
    w = np.ones(len(y)) if w is None else np.asarray(w, float)
    sw = np.sqrt(w)
    Xw, yw = Xv * sw[:, None], y * sw
    XtX_inv = np.linalg.pinv(Xw.T @ Xw)
    beta = XtX_inv @ Xw.T @ yw
    e = yw - Xw @ beta
    n, k = Xw.shape
    se = np.sqrt(np.diag(XtX_inv) * (e @ e) / (n - k))
    meat = (Xw * e[:, None]).T @ (Xw * e[:, None])
    se_hc1 = np.sqrt(np.diag(XtX_inv @ meat @ XtX_inv) * n / (n - k))
    out = pd.DataFrame({"coef": beta, "se": se, "se_hc1": se_hc1}, index=X.columns)
    if cluster is not None:
        cl = np.asarray(cluster)
        G = len(np.unique(cl))
        S = np.zeros((k, k))
        for g in np.unique(cl):
            s = (Xw[cl == g] * e[cl == g][:, None]).sum(axis=0)
            S += np.outer(s, s)
        V = XtX_inv @ S @ XtX_inv * G / (G - 1) * (n - 1) / (n - k)
        out["se_cluster"] = np.sqrt(np.diag(V))
    ybar = np.average(y, weights=w)
    out.attrs["r2"] = 1 - np.sum(w * (y - Xv @ beta) ** 2) / np.sum(w * (y - ybar) ** 2)
    out.attrs["n"] = n
    return out

def bootstrap(df: pd.DataFrame, stat, reps=1000, seed=20261129):
    """Resample rows with replacement; returns the 2.5% and 97.5% percentiles of stat(df_sample)."""
    rng = np.random.default_rng(seed)
    vals = [stat(df.iloc[rng.integers(0, len(df), len(df))]) for _ in range(reps)]
    return np.nanpercentile(vals, [2.5, 97.5], axis=0)


def cluster_bootstrap(df: pd.DataFrame, cluster, stat, reps=1000, seed=20261129):
    """Resample whole clusters (e.g. municípios) with replacement, so spatially dependent parishes move together."""
    rng = np.random.default_rng(seed)
    groups = {g: x for g, x in df.groupby(cluster)}
    keys = np.array(list(groups))
    vals = [stat(pd.concat([groups[k] for k in rng.choice(keys, len(keys))])) for _ in range(reps)]
    return np.nanpercentile(vals, [2.5, 97.5], axis=0)


# ---- sensitivity log ---------------------------------------------------------------------------------------
def log_sensitivity(path, notebook, rows):
    """rows: list of dicts with indicator, choice, value, metric, result, rho_vs_default. `metric` says what `result`
    is: share (a national share), count, spearman, r2, slope, ratio or pp. Replaces this notebook's rows; every row
    carries the build id, so rows left from another build are caught by the site's data check."""
    from .contract import BUILD_ID
    new = pd.DataFrame(rows).assign(notebook=notebook, build_id=BUILD_ID)
    try:
        old = pd.read_csv(path)
        old = old[old.notebook != notebook]
    except FileNotFoundError:
        old = pd.DataFrame()
    if "metric" not in old.columns or "build_id" not in old.columns:
        old = pd.DataFrame()
    pd.concat([old, new], ignore_index=True)[["build_id", "notebook", "indicator", "choice", "value", "metric", "result", "rho_vs_default"]].to_csv(path, index=False)
