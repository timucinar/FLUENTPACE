"""Out-of-control degree, measurement spread, normality tests and data entry helpers."""
import math
from statistics import NormalDist

import numpy as np

try:
    from scipy import stats as scipy_stats
except ImportError:
    scipy_stats = None


def gum_spread(u_rep, resolution, k=2.0):
    """Expanded uncertainty s = k * sqrt(u_rep^2 + (resolution / sqrt(12))^2)."""
    u_c = ( u_rep ** 2 + ( resolution / math.sqrt(12) ) ** 2 ) ** 0.5
    return k * u_c


def ooc_degree_upper(x, s, U):
    """Share of the area of the triangle (x - s, x, x + s) above the limit U."""
    if s <= 0:
        return 1.0 if x > U else 0.0
    if U >= x + s:
        return 0.0
    if U >= x:
        return ( x + s - U ) ** 2 / ( 2 * s ** 2 )
    if U >= x - s:
        return 1.0 - ( U - ( x - s ) ) ** 2 / ( 2 * s ** 2 )
    return 1.0


def ooc_degree_lower(x, s, L):
    """Share of the area of the triangle (x - s, x, x + s) below the limit L."""
    if s <= 0:
        return 1.0 if x < L else 0.0
    if L <= x - s:
        return 0.0
    if L <= x:
        return ( L - ( x - s ) ) ** 2 / ( 2 * s ** 2 )
    if L <= x + s:
        return 1.0 - ( x + s - L ) ** 2 / ( 2 * s ** 2 )
    return 1.0


OOC_CLASS_LABELS = {
    'en': ["In control", "Borderline", "Out of control", "Completely out of control"],
    'tr': ["Kontrol altında", "Sınırda", "Kontrol dışında", "Tamamen kontrol dışında"],
}


def ooc_class(D):
    """0 in control, 1 borderline, 2 out of control, 3 completely out of control."""
    if D <= 0.0:
        return 0
    if D < 0.5:
        return 1
    if D < 1.0:
        return 2
    return 3


_STDNORM = NormalDist()


def repeatability_spread(table, resolution, k=2.0, sigma_process=None):
    """Spread s from a repeatability study.

    table is m x n (rows = repeated readings, columns = samples); empty cells may
    be NaN. u_rep is the pooled within-sample standard deviation, weighted by the
    degrees of freedom when the number of readings differs.
    """
    t = np.asarray(table, dtype=float)
    if t.ndim != 2:
        raise ValueError("The repeatability table must be two-dimensional.")
    items = []
    num = 0.0
    den = 0
    for j in range(t.shape[1]):
        col = t[:, j]
        col = col[~np.isnan(col)]
        cnt = len(col)
        if cnt < 2:
            raise ValueError("Sample {} needs at least two readings.".format(j + 1))
        var = float(np.var(col, ddof=1))
        items.append({'count': cnt, 'mean': float(np.mean(col)), 'sd': var ** 0.5, 'var': var})
        num += (cnt - 1) * var
        den += cnt - 1
    u_rep = (num / den) ** 0.5
    u_res = float(resolution) / math.sqrt(12.0)
    u_c = (u_rep ** 2 + u_res ** 2) ** 0.5
    s = float(k) * u_c
    out = {'items': items, 'u_rep': u_rep, 'u_res': u_res, 'u_c': u_c, 's': s,
           'k': float(k), 'resolution': float(resolution), 'n': t.shape[1], 'm': t.shape[0],
           'sigma': sigma_process, 'ratio': None, 'rating': None}
    if sigma_process is not None and sigma_process > 0:
        out['ratio'] = u_c / sigma_process
        out['rating'] = msa_rating(out['ratio'])
    return out


def msa_rating(ratio):
    """AIAG MSA rating of the ratio u_c / sigma."""
    if ratio < 0.1:
        return "Good (<10%)"
    if ratio <= 0.3:
        return "Acceptable (10-30%)"
    return "Inadequate (>30%)"


def repeatability_text(rep):
    t = ["Spread s from the repeatability study (Eq. 26): {} samples x {} repeated readings".format(rep['n'], rep['m'])]
    t.append("Sample\tReadings\tMean\tStd. dev.\tVariance")
    for j, it in enumerate(rep['items']):
        t.append("{}\t{}\t{:.6f}\t{:.3e}\t{:.3e}".format(j + 1, it['count'], it['mean'], it['sd'], it['var']))
    t.append("Repeatability u_rep = {:.6g}".format(rep['u_rep']))
    t.append("Resolution component u_res = {:.6g} / sqrt(12) = {:.6g}".format(rep['resolution'], rep['u_res']))
    t.append("Combined standard uncertainty u_c = {:.6g}".format(rep['u_c']))
    t.append("Spread s = k * u_c = {:g} * {:.6g} = {:.6g}".format(rep['k'], rep['u_c'], rep['s']))
    if rep['ratio'] is not None:
        t.append("Measurement system / process ratio u_c / sigma = {:.6g} / {:.6g} = {:.4f} -> {}".format(
            rep['u_c'], rep['sigma'], rep['ratio'], rep['rating']))
    return "\n".join(t)


def _poly(c, x):
    r = 0.0
    for v in reversed(c):
        r = r * x + v
    return r


def _shapiro_wilk_own(x):
    """Shapiro-Wilk W and p value, Royston (1995) algorithm AS R94."""
    x = np.sort(np.asarray(x, dtype=float))
    n = len(x)
    if n < 3:
        raise ValueError("Shapiro-Wilk needs at least 3 values.")
    rng = x[-1] - x[0]
    if rng <= 0:
        return 1.0, 1.0
    if n == 3:
        a = np.array([-math.sqrt(0.5), 0.0, math.sqrt(0.5)])
    else:
        m = np.array([_STDNORM.inv_cdf((i - 0.375) / (n + 0.25)) for i in range(1, n + 1)])
        summ2 = float(np.sum(m ** 2))
        ssumm2 = math.sqrt(summ2)
        u = 1.0 / math.sqrt(n)
        an = m[-1] / ssumm2 + _poly([0.0, 0.221157, -0.147981, -2.071190, 4.434685, -2.706056], u)
        if n > 5:
            an1 = m[-2] / ssumm2 + _poly([0.0, 0.042981, -0.293762, -1.752461, 5.682633, -3.582633], u)
            eps = (summ2 - 2 * m[-1] ** 2 - 2 * m[-2] ** 2) / (1 - 2 * an ** 2 - 2 * an1 ** 2)
            a = m / math.sqrt(eps)
            a[-1], a[-2], a[0], a[1] = an, an1, -an, -an1
        else:
            eps = (summ2 - 2 * m[-1] ** 2) / (1 - 2 * an ** 2)
            a = m / math.sqrt(eps)
            a[-1], a[0] = an, -an
    xm = x - x.mean()
    W = float(np.dot(a, x) ** 2 / np.dot(xm, xm))
    W = min(W, 1.0)
    if n == 3:
        p = 6.0 / math.pi * (math.asin(math.sqrt(W)) - math.asin(math.sqrt(0.75)))
        return W, max(p, 0.0)
    if W >= 1.0:
        return W, 1.0
    if n <= 11:
        gamma = -2.273 + 0.459 * n
        mu = 0.5440 - 0.39978 * n + 0.025054 * n ** 2 - 0.0006714 * n ** 3
        sigma = math.exp(1.3822 - 0.77857 * n + 0.062767 * n ** 2 - 0.0020322 * n ** 3)
        arg = gamma - math.log(1 - W)
        if arg <= 0:
            return W, 0.0
        z = (-math.log(arg) - mu) / sigma
    else:
        ln = math.log(n)
        mu = -1.5861 - 0.31082 * ln - 0.083751 * ln ** 2 + 0.0038915 * ln ** 3
        sigma = math.exp(-0.4803 - 0.082676 * ln + 0.0030302 * ln ** 2)
        z = (math.log(1 - W) - mu) / sigma
    return W, _STDNORM.cdf(-z)


def shapiro_wilk(x):
    """Shapiro-Wilk (W, p); uses scipy when it is installed."""
    if scipy_stats is None:
        return _shapiro_wilk_own(x)
    r = scipy_stats.shapiro(np.asarray(x, dtype=float))
    return float(r[0]), float(r[1])


def _betacf(a, b, x):
    MAXIT, EPS, FPMIN = 300, 3e-16, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > FPMIN else FPMIN)
    h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > FPMIN else FPMIN)
        c = 1.0 + aa / c
        c = c if abs(c) > FPMIN else FPMIN
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > FPMIN else FPMIN)
        c = 1.0 + aa / c
        c = c if abs(c) > FPMIN else FPMIN
        de = d * c
        h *= de
        if abs(de - 1.0) < EPS:
            break
    return h


def _betainc(a, b, x):
    """Regularized incomplete beta function I_x(a, b)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lbt) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lbt) * _betacf(b, a, 1 - x) / b


def f_sf(F, d1, d2):
    """Upper tail probability of the F distribution."""
    if scipy_stats is not None:
        return float(scipy_stats.f.sf(F, d1, d2))
    if F <= 0:
        return 1.0
    return _betainc(d2 / 2.0, d1 / 2.0, d2 / (d2 + d1 * F))


def normality_stats(x, zcrit=1.96):
    """Skewness (G1), excess kurtosis (G2), their z values and Shapiro-Wilk p.

    The data pass the z test when both |z| values are below zcrit.
    """
    x = np.asarray(x, dtype=float)
    N = len(x)
    mean = float(np.mean(x))
    sd = float(np.std(x, ddof=1))
    if N < 4 or sd == 0:
        raise ValueError("At least 4 values with non-zero spread are needed.")
    zs = (x - mean) / sd
    skew = N / ((N - 1) * (N - 2)) * float(np.sum(zs ** 3))
    kurt = N * (N + 1) / ((N - 1) * (N - 2) * (N - 3)) * float(np.sum(zs ** 4)) - 3 * (N - 1) ** 2 / ((N - 2) * (N - 3))
    seSkew = math.sqrt(6.0 * N * (N - 1) / ((N - 2) * (N + 1) * (N + 3)))
    seKurt = 2 * seSkew * math.sqrt((N ** 2 - 1) / ((N - 3) * (N + 5)))
    W, p = shapiro_wilk(x)
    zSkew, zKurt = skew / seSkew, kurt / seKurt
    return {'N': N, 'mean': mean, 'sd': sd, 'skew': skew, 'seSkew': seSkew, 'zSkew': zSkew,
            'kurt': kurt, 'seKurt': seKurt, 'zKurt': zKurt, 'W': W, 'p': p,
            'zPass': abs(zSkew) < zcrit and abs(zKurt) < zcrit}


def random_effects_anova(xbars, variances, n):
    """One-way random-effects ANOVA for subgroups of equal size n."""
    xbars = np.asarray(xbars, dtype=float)
    variances = np.asarray(variances, dtype=float)
    k = len(xbars)
    gm = float(np.mean(xbars))
    SSB = n * float(np.sum((xbars - gm) ** 2))
    SSW = (n - 1) * float(np.sum(variances))
    dfB, dfW = k - 1, k * (n - 1)
    MSB, MSW = SSB / dfB, SSW / dfW
    F = MSB / MSW if MSW > 0 else math.inf
    p = f_sf(F, dfB, dfW) if math.isfinite(F) else 0.0
    comp = max(0.0, (MSB - MSW) / n)
    share = comp / (comp + MSW) if (comp + MSW) > 0 else 0.0
    return {'k': k, 'n': n, 'grandMean': gm, 'SSB': SSB, 'SSW': SSW, 'dfB': dfB, 'dfW': dfW,
            'MSB': MSB, 'MSW': MSW, 'F': F, 'p': p, 'component': comp, 'share': share}


def qq_points(x):
    """Sorted values, Blom normal scores and the reference line of a Q-Q plot."""
    x = np.sort(np.asarray(x, dtype=float))
    N = len(x)
    z = np.array([_STDNORM.inv_cdf((i - 0.375) / (N + 0.25)) for i in range(1, N + 1)])
    ref = float(np.mean(x)) + float(np.std(x, ddof=1)) * z
    return x, z, ref


def nelson_rules(values, cl, sigma):
    """Nelson rules 2, 5 and 6; each signal is reported at the last point of its window.

    rule 2: 9 points in a row on the same side of CL
    rule 5: 2 of 3 points beyond 2 sigma on the same side
    rule 6: 4 of 5 points beyond 1 sigma on the same side
    Rule 1 (points outside the limits) is evaluated by the caller.
    """
    v = list(values)
    out = {2: [], 5: [], 6: []}
    for i in range(len(v)):
        if i >= 8:
            w = v[i - 8:i + 1]
            if sum(1 for a in w if a > cl) == 9 or sum(1 for a in w if a < cl) == 9:
                out[2].append(i)
        if sigma is not None and sigma > 0:
            if i >= 2:
                w = v[i - 2:i + 1]
                if sum(1 for a in w if a > cl + 2 * sigma) >= 2 or sum(1 for a in w if a < cl - 2 * sigma) >= 2:
                    out[5].append(i)
            if i >= 4:
                w = v[i - 4:i + 1]
                if sum(1 for a in w if a > cl + sigma) >= 4 or sum(1 for a in w if a < cl - sigma) >= 4:
                    out[6].append(i)
    return out


def spread_sensitivity(xbars, U, L, s, factors=(0.5, 1, 2, 5, 20)):
    """Class counts of the x-bar chart for multiples of the spread s."""
    rows = []
    for f in factors:
        ss = s * f
        D = [max(ooc_degree_upper(x, ss, U), ooc_degree_lower(x, ss, L)) for x in xbars]
        rows.append({'s': ss, 'in': sum(1 for d in D if d <= 0),
                     'border': sum(1 for d in D if 0 < d < 0.5),
                     'out': sum(1 for d in D if d >= 0.5)})
    return rows


def detectEntryType(value):
    """Entry type from the format of a value cell.

    3.311 -> Approximately, 3.30-3.32 -> Between, 3.30-3.31-3.32 -> L-M-H.
    A decimal comma is accepted; the numbers must be in increasing order.
    """
    if value is None or (isinstance(value, float) and math.isnan(value)):
        raise ValueError("empty cell")
    if isinstance(value, (int, float, np.integer, np.floating)) and not isinstance(value, bool):
        return "Approximately", repr(float(value))
    text = str(value).strip().replace(" ", "").replace(",", ".").replace("\u2013", "-").replace("\u2212", "-")
    parts = text.split("-")
    if any(p == "" for p in parts):
        raise ValueError("'{}' is not a number, number-number or number-number-number".format(value))
    try:
        nums = [float(p) for p in parts]
    except ValueError:
        raise ValueError("'{}' is not a number, number-number or number-number-number".format(value))
    if len(nums) == 1:
        return "Approximately", repr(nums[0])
    if any(nums[k] > nums[k + 1] for k in range(len(nums) - 1)):
        raise ValueError("'{}': values must be in increasing order".format(value))
    if len(nums) == 2:
        return "Between", "{!r}-{!r}".format(nums[0], nums[1])
    if len(nums) == 3:
        return "L-M-H", "{!r}-{!r}-{!r}".format(nums[0], nums[1], nums[2])
    raise ValueError("'{}' has more than three numbers".format(value))


def entryCentre(entryType, value):
    """Centre of an entry: the value, the midpoint (Between) or M (L-M-H)."""
    entryType = str(entryType)
    text = str(value).strip().replace(" ", "").replace(",", ".")
    if entryType == "Between":
        lo, hi = text.split("-")
        return (float(lo) + float(hi)) / 2
    if entryType == "L-M-H":
        return float(text.split("-")[1])
    return float(text)


def infer_resolution(values):
    """Instrument resolution guessed from the number of decimals, e.g. 3.311 -> 0.001."""
    dec = 0
    for v in values:
        t = "{:.10f}".format(float(v)).rstrip("0")
        if "." in t:
            dec = max(dec, len(t.split(".")[1]))
    return 10.0 ** (-dec)


_GRADE_ALIASES = {
    "very low": "Very Low", "vl": "Very Low", "çok düşük": "Very Low", "cok dusuk": "Very Low", "çd": "Very Low",
    "low": "Low", "l": "Low", "düşük": "Low", "dusuk": "Low", "d": "Low",
    "moderate": "Moderate", "medium": "Moderate", "m": "Moderate", "orta": "Moderate", "o": "Moderate",
    "high": "High", "h": "High", "yüksek": "High", "yuksek": "High", "y": "High",
    "very high": "Very High", "vh": "Very High", "çok yüksek": "Very High", "cok yuksek": "Very High", "çy": "Very High",
}


def normalizeGradeLabel(value):
    """Full linguistic grade name for a label or abbreviation (H -> High); None if unknown."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    key = " ".join(str(value).strip().lower().replace("_", " ").replace("-", " ").split())
    return _GRADE_ALIASES.get(key)
