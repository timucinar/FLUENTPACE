"""Spherical fuzzy process capability indices and the 10-rule fuzzy inference system."""
import math
from dataclasses import dataclass, field
from statistics import NormalDist
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from PyQt5 import QtWidgets

# d2 constants for subgroup sizes 2..25
D2 = {
    2: 1.128, 3: 1.693, 4: 2.059, 5: 2.326, 6: 2.534, 7: 2.704, 8: 2.847,
    9: 2.970, 10: 3.078, 11: 3.173, 12: 3.258, 13: 3.336, 14: 3.407,
    15: 3.472, 16: 3.532, 17: 3.588, 18: 3.640, 19: 3.689, 20: 3.735,
    21: 3.778, 22: 3.819, 23: 3.858, 24: 3.895, 25: 3.931,
}

Z95 = NormalDist().inv_cdf(0.95)

INF = math.inf

# Trapezoidal classes (a, b, c, d) of Cpk and of the relative uncertainty U
CPK_CLASSES: Dict[str, Tuple[float, float, float, float]] = {
    "Inadequate":      (-INF, -INF, 0.90, 1.10),
    "Barely adequate": (0.90, 1.10, 1.23, 1.43),
    "Adequate":        (1.23, 1.43, 1.57, 1.77),
    "Highly adequate": (1.57, 1.77, 1.90, 2.10),
    "Excellent":       (1.90, 2.10, INF, INF),
}
U_CLASSES: Dict[str, Tuple[float, float, float, float]] = {
    "Sufficient precision":   (-INF, -INF, 0.15, 0.25),
    "Insufficient precision": (0.15, 0.25, INF, INF),
}

# Rule base: (Cpk class, precision class) -> performance class
RULES: List[Tuple[str, str, str]] = [
    ("Inadequate",      "Sufficient precision",   "Poor"),
    ("Inadequate",      "Insufficient precision", "Poor"),
    ("Barely adequate", "Sufficient precision",   "Moderate"),
    ("Barely adequate", "Insufficient precision", "Poor"),
    ("Adequate",        "Sufficient precision",   "Good"),
    ("Adequate",        "Insufficient precision", "Moderate"),
    ("Highly adequate", "Sufficient precision",   "Very good"),
    ("Highly adequate", "Insufficient precision", "Good"),
    ("Excellent",       "Sufficient precision",   "Excellent"),
    ("Excellent",       "Insufficient precision", "Very good"),
]

# Peak values of the performance classes used for defuzzification
CLASS_PEAKS: Dict[str, float] = {
    "Poor": 0.0, "Moderate": 25.0, "Good": 50.0, "Very good": 75.0,
    "Excellent": 100.0,
}

Triple = Tuple[float, float, float]


def trapezoid(x: float, abcd: Tuple[float, float, float, float]) -> float:
    """Membership of a crisp x in a trapezoid (a, b, c, d); +/-inf allowed."""
    a, b, c, d = abcd
    if b <= x <= c:
        return 1.0
    if x < b:
        if x <= a:
            return 0.0
        return (x - a) / (b - a)
    if x >= d:
        return 0.0
    return (d - x) / (d - c)


def _pieces(points: Sequence[Tuple[float, float]]):
    """Line segments of a piecewise linear membership function."""
    return [(points[i], points[i + 1]) for i in range(len(points) - 1)]


def _trap_points(abcd, lo, hi):
    """Trapezoid as a list of (x, mu) on [lo, hi] (infinite ends clipped)."""
    a, b, c, d = abcd
    pts = []
    if a == -INF:
        pts.append((lo, 1.0))
    else:
        pts += [(min(a, lo), 0.0), (a, 0.0)]
        pts.append((b, 1.0))
    if d == INF:
        pts.append((hi, 1.0))
    else:
        pts.append((c, 1.0))
        pts += [(d, 0.0), (max(d, hi), 0.0)]
    pts = sorted(set(pts))
    return pts


def possibility(tri: Triple, abcd) -> float:
    """Possibility sup_x min(tri(x), mu_A(x)) of a triangular number (L, M, U).

    Both membership functions are piecewise linear, so the supremum lies on a
    breakpoint or on an intersection of two segments.
    """
    L, M, U = tri
    if not (L <= M <= U):
        raise ValueError("triangular number must satisfy L <= M <= U")
    if L == U:
        return trapezoid(M, abcd)
    if trapezoid(M, abcd) == 1.0:
        return 1.0

    finite = [v for v in abcd if math.isfinite(v)]
    lo = min([L] + finite) - 1.0
    hi = max([U] + finite) + 1.0

    def tri_mu(x):
        if x < L or x > U:
            return 0.0
        if x <= M:
            return 1.0 if M == L else (x - L) / (M - L)
        return 1.0 if U == M else (U - x) / (U - M)

    candidates = {L, M, U} | {v for v in finite}
    tri_pts = [(lo, 0.0), (L, 0.0), (M, 1.0), (U, 0.0), (hi, 0.0)]
    trap_pts = _trap_points(abcd, lo, hi)
    for (x1, y1), (x2, y2) in _pieces(tri_pts):
        for (u1, v1), (u2, v2) in _pieces(trap_pts):
            if x2 <= x1 or u2 <= u1:
                continue
            s1 = (y2 - y1) / (x2 - x1)
            s2 = (v2 - v1) / (u2 - u1)
            if s1 == s2:
                continue
            x = (v1 - y1 + s1 * x1 - s2 * u1) / (s1 - s2)
            if max(x1, u1) - 1e-12 <= x <= min(x2, u2) + 1e-12:
                candidates.add(x)
    return max(min(tri_mu(x), trapezoid(x, abcd)) for x in candidates)


def aggregate_spherical(mu, nu, pi) -> Triple:
    """Spherical fuzzy weighted average with equal weights."""
    mu, nu, pi = (np.asarray(v, float) for v in (mu, nu, pi))
    w = 1.0 / len(mu)
    p1 = np.prod((1.0 - mu ** 2) ** w)
    p2 = np.prod((1.0 - mu ** 2 - pi ** 2) ** w)
    return (math.sqrt(max(0.0, 1.0 - p1)),
            float(np.prod(nu ** w)),
            math.sqrt(max(0.0, p1 - p2)))


def spherical_factor(mu: float, nu: float, pi: float) -> float:
    """Score factor sqrt(sqrt((mu^2 + (1-nu)^2)(1-pi)^2 / 2))."""
    return math.sqrt(math.sqrt((mu ** 2 + (1.0 - nu) ** 2) * (1.0 - pi) ** 2 / 2.0))


def aggregate_grades(grades: np.ndarray, n: int) -> Triple:
    """Aggregate the grades within each subgroup, then across subgroups."""
    m = len(grades) // n
    per_sub = [aggregate_spherical(*grades[j * n:(j + 1) * n].T) for j in range(m)]
    return aggregate_spherical(*np.array(per_sub).T)


@dataclass
class SpecLimits:
    lsl: float
    usl: float
    target: Optional[float] = None
    spread: Optional[float] = None

    def check(self):
        if not self.lsl < self.usl:
            raise ValueError("LSL must be smaller than USL")
        if self.target is not None and not self.lsl <= self.target <= self.usl:
            raise ValueError("Target must lie between LSL and USL")


@dataclass
class CapabilityResult:
    n: int
    m: int
    N: int
    mean: Triple
    r_bar: float
    sigma_within: float
    s_total: float
    spec_spread: float
    grades: Triple
    factor: float
    indices: Dict[str, Triple] = field(default_factory=dict)

    def crisp(self, name: str) -> float:
        return self.indices[name][1]


def _sub(a: Triple, b: Triple) -> Triple:
    """Fuzzy a - b = (aL - bU, aM - bM, aU - bL)."""
    return (a[0] - b[2], a[1] - b[1], a[2] - b[0])


def _div(a: Triple, k: float) -> Triple:
    return (a[0] / k, a[1] / k, a[2] / k)


def _min(a: Triple, b: Triple) -> Triple:
    return (min(a[0], b[0]), min(a[1], b[1]), min(a[2], b[2]))


def capability_indices(data: np.ndarray, n: int, spec: SpecLimits) -> CapabilityResult:
    """Spherical fuzzy Cp, Cpk, Pp, Ppk, Cpm and Cpmk.

    data holds the rows (L, M, U, mu, nu, pi) in subgroup order, m * n rows.
    If spec.spread is None the limits get the mean half-width of the data.
    """
    spec.check()
    data = np.asarray(data, float)
    if data.shape[1] < 6:
        raise ValueError("data must have columns L, M, U, mu, nu, pi")
    N = len(data)
    if N % n:
        raise ValueError("number of rows is not a multiple of the subgroup size")
    if n not in D2:
        raise ValueError("d2 is tabulated for subgroup sizes 2..25")
    m = N // n
    L, M, U = data[:, 0], data[:, 1], data[:, 2]

    mean = (float(L.mean()), float(M.mean()), float(U.mean()))
    # within-subgroup sigma = R-bar / d2
    Mm = M.reshape(m, n)
    r_bar = float((Mm.max(axis=1) - Mm.min(axis=1)).mean())
    sigma = r_bar / D2[n]
    s_tot = float(M.std(ddof=1))

    grades = aggregate_grades(data[:, 3:6], n)
    factor = spherical_factor(*grades)

    s = spec.spread if spec.spread is not None else float(((U - L) / 2).mean())
    lsl = (spec.lsl - s, spec.lsl, spec.lsl + s)
    usl = (spec.usl - s, spec.usl, spec.usl + s)

    # The score factor scales limits, mean and sigma alike and therefore
    # cancels in every index.
    f = factor
    lslN, uslN, meanN = (tuple(v * f for v in t) for t in (lsl, usl, mean))
    sigN, stotN = sigma * f, s_tot * f

    width = _sub(uslN, lslN)
    upper = _sub(uslN, meanN)
    lower = _sub(meanN, lslN)

    idx: Dict[str, Triple] = {}
    idx["Cp"] = _div(width, 6 * sigN)
    idx["Cpu"] = _div(upper, 3 * sigN)
    idx["Cpl"] = _div(lower, 3 * sigN)
    idx["Cpk"] = _min(idx["Cpu"], idx["Cpl"])
    idx["Pp"] = _div(width, 6 * stotN)
    idx["Ppk"] = _min(_div(upper, 3 * stotN), _div(lower, 3 * stotN))
    if spec.target is not None:
        tau = math.sqrt(sigN ** 2 + (meanN[1] - spec.target * f) ** 2)
        idx["Cpm"] = _div(width, 6 * tau)
        idx["Cpmk"] = _min(_div(upper, 3 * tau), _div(lower, 3 * tau))

    return CapabilityResult(n=n, m=m, N=N, mean=mean, r_bar=r_bar,
                            sigma_within=sigma, s_total=s_tot, spec_spread=s,
                            grades=grades, factor=factor, indices=idx)


def bissell(cpk_m: float, N: int) -> Tuple[float, float]:
    """Bissell one-sided 95 % lower bound of Cpk and U = (Cpk - LCB) / Cpk."""
    lcb = cpk_m - Z95 * math.sqrt(1.0 / (9.0 * N) + cpk_m ** 2 / (2.0 * (N - 1)))
    if cpk_m <= 0:
        return lcb, INF
    return lcb, (cpk_m - lcb) / cpk_m


@dataclass
class FISResult:
    cpk: Triple
    N: int
    lcb: float
    U: float
    mu_cpk: Dict[str, float]
    mu_u: Dict[str, float]
    strengths: List[Tuple[str, str, str, float]]
    activation: Dict[str, float]
    score: float
    best_class: str


def evaluate_fis(cpk: Triple, N: int) -> FISResult:
    """Product-sum inference over the 10-rule base."""
    lcb, U = bissell(cpk[1], N)
    mu_cpk = {k: possibility(cpk, v) for k, v in CPK_CLASSES.items()}
    mu_u = {k: trapezoid(U, v) for k, v in U_CLASSES.items()}
    strengths = []
    act = {o: 0.0 for o in CLASS_PEAKS}
    for a, b, o in RULES:
        w = mu_cpk[a] * mu_u[b]
        strengths.append((a, b, o, w))
        act[o] += w
    tot = sum(act.values())
    score = sum(CLASS_PEAKS[o] * a for o, a in act.items()) / tot
    # on a tie the higher class wins
    best = max(CLASS_PEAKS, key=lambda o: (round(act[o], 12), CLASS_PEAKS[o]))
    return FISResult(cpk=cpk, N=N, lcb=lcb, U=U, mu_cpk=mu_cpk, mu_u=mu_u,
                     strengths=strengths, activation=act, score=score,
                     best_class=best)


def bootstrap_ci(data: np.ndarray, n: int, spec: SpecLimits, B: int = 5000,
                 seed: Optional[int] = 1, level: float = 0.95) -> Dict[str, Tuple[float, float]]:
    """Bootstrap percentile intervals of the crisp indices (whole subgroups are resampled)."""
    data = np.asarray(data, float)
    m = len(data) // n
    groups = data.reshape(m, n, data.shape[1])
    rng = np.random.default_rng(seed)
    spec_b = SpecLimits(spec.lsl, spec.usl, spec.target,
                        spec.spread if spec.spread is not None
                        else float(((data[:, 2] - data[:, 0]) / 2).mean()))
    names = ["Cp", "Cpk", "Pp", "Ppk"] + (["Cpm", "Cpmk"] if spec.target is not None else [])
    out = {k: [] for k in names}
    for _ in range(B):
        sample = groups[rng.integers(0, m, m)].reshape(-1, data.shape[1])
        r = capability_indices(sample, n, spec_b)
        for k in names:
            out[k].append(r.crisp(k))
    a = (1 - level) / 2
    return {k: (float(np.quantile(v, a)), float(np.quantile(v, 1 - a))) for k, v in out.items()}


def report_text(cap: CapabilityResult, fis: FISResult, spec: SpecLimits,
                ci: Optional[Dict[str, Tuple[float, float]]] = None) -> str:
    t = []
    t.append("Process capability (LSL = {:g}, USL = {:g}{})".format(
        spec.lsl, spec.usl, "" if spec.target is None else ", T = {:g}".format(spec.target)))
    t.append("N = {}, subgroups m = {}, n = {}".format(cap.N, cap.m, cap.n))
    t.append("Mean = {:.4f}   R-bar = {:.4f}   sigma = R-bar/d2 = {:.4f}   s_tot = {:.4f}".format(
        cap.mean[1], cap.r_bar, cap.sigma_within, cap.s_total))
    t.append("Aggregated grades (mu, nu, pi) = ({:.3f}, {:.3f}, {:.3f}), factor = {:.3f} (cancels in the indices)".format(
        *cap.grades, cap.factor))
    t.append("")
    head = "Index\tL\tM\tU" + ("\t95% bootstrap" if ci else "")
    t.append(head)
    for k in ["Cp", "Cpu", "Cpl", "Cpk", "Pp", "Ppk", "Cpm", "Cpmk"]:
        if k not in cap.indices:
            continue
        L, M, U = cap.indices[k]
        line = "{}:\t{:.2f}\t{:.2f}\t{:.2f}".format(k, L, M, U)
        if ci and k in ci:
            line += "\t{:.2f} - {:.2f}".format(*ci[k])
        t.append(line)
    if spec.target is None:
        t.append("Cpm, Cpmk: no target value given.")
    t.append("")
    t.append("Fuzzy assessment: Cpk~ = ({:.2f}, {:.2f}, {:.2f}), N = {}".format(*fis.cpk, fis.N))
    t.append("Bissell 95% lower bound = {:.2f}, relative uncertainty U = {:.3f}".format(fis.lcb, fis.U))
    act = ", ".join("{} {:.2f}".format(o, a) for o, a in fis.activation.items() if a > 0)
    t.append("Activated classes: " + act)
    t.append("Performance score = {:.1f} / 100, class: {}".format(fis.score, fis.best_class))
    return "\n".join(t)


def ask_spec_limits(parent=None, defaults: Optional[SpecLimits] = None) -> Optional[SpecLimits]:
    """Dialog for LSL, USL, target T and the optional spread s. None if skipped."""
    dlg = QtWidgets.QDialog(parent)
    dlg.setWindowTitle("Specification limits for capability analysis")
    dlg.setMinimumWidth(560)
    outer = QtWidgets.QVBoxLayout(dlg)
    form = QtWidgets.QFormLayout()
    info = QtWidgets.QLabel(
        "These are the product specification limits (LSL/USL) from the drawing, "
        "datasheet or customer requirement. They are used only for the capability "
        "indices (Cp, Cpk, Pp, Ppk, Cpm, Cpmk).\n"
        "The control limits (UCL/LCL) are NOT entered here: they are calculated "
        "automatically from the data.\n"
        "Press 'Skip capability analysis' to see only the control charts.", dlg)
    info.setWordWrap(True)
    info.setObjectName("infoBox")
    outer.addWidget(info)
    outer.addLayout(form)
    fields = {}
    for key, label in [("lsl", "LSL"), ("usl", "USL"),
                       ("target", "Target T (optional)"),
                       ("spread", "Spread s of the limits (optional)")]:
        e = QtWidgets.QLineEdit(dlg)
        if defaults is not None and getattr(defaults, key) is not None:
            e.setText(str(getattr(defaults, key)))
        form.addRow(label, e)
        fields[key] = e
    buttons = QtWidgets.QDialogButtonBox(
        QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel, parent=dlg)
    buttons.button(QtWidgets.QDialogButtonBox.Cancel).setText("Skip capability analysis")
    form.addRow(buttons)
    buttons.accepted.connect(dlg.accept)
    buttons.rejected.connect(dlg.reject)

    while True:
        if dlg.exec_() != QtWidgets.QDialog.Accepted:
            return None
        try:
            def num(key, required):
                txt = fields[key].text().strip().replace(",", ".")
                if not txt:
                    if required:
                        raise ValueError("{} is required".format(key.upper()))
                    return None
                return float(txt)
            spec = SpecLimits(num("lsl", True), num("usl", True),
                              num("target", False), num("spread", False))
            spec.check()
            return spec
        except ValueError as exc:
            QtWidgets.QMessageBox.warning(dlg, "Specification limits", str(exc))


def run_capability(data: np.ndarray, n: int, spec: SpecLimits,
                   bootstrap: int = 0) -> Tuple[CapabilityResult, FISResult, str]:
    cap = capability_indices(data, n, spec)
    fis = evaluate_fis(cap.indices["Cpk"], cap.N)
    ci = bootstrap_ci(data, n, spec, B=bootstrap) if bootstrap else None
    return cap, fis, report_text(cap, fis, spec, ci)
