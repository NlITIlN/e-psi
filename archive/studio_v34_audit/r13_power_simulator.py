import math
from dataclasses import dataclass
from typing import Literal, Optional, Dict, Any, List
import numpy as np
from scipy.stats import beta, binom, betabinom


def clopper_pearson_upper(x: int, m: int, alpha: float = 0.05) -> float:
    if m <= 0:
        return float("nan")
    if x >= m:
        return 1.0
    return float(beta.ppf(1.0 - alpha, x + 1, m - x))


def clopper_pearson_lower(c: int, m: int, alpha: float = 0.05) -> float:
    if m <= 0:
        return float("nan")
    if c <= 0:
        return 0.0
    return float(beta.ppf(alpha, c, m - c + 1))


def max_allowed_fp(m_hold: int, fpr_limit: float = 0.10, alpha: float = 0.05) -> int:
    """Наибольшее число ложных тревог x на m_hold негативах с UB <= fpr_limit."""
    best = -1
    for x in range(m_hold + 1):
        if clopper_pearson_upper(x, m_hold, alpha) <= fpr_limit:
            best = x
        else:
            break
    return best


def select_rank(
    n_cal: int,
    rule: Literal["marginal", "exceedance"] = "marginal",
    q_cal: float = 0.05,
    r: float = 0.10,
    delta: float = 0.05,
) -> int:
    """Возвращает 1-индексированный ранг k (или n_cal + 1 при отсутствии конечного решения)."""
    if rule == "marginal":
        k = int(math.ceil((n_cal + 1) * (1.0 - q_cal)))
        return min(max(k, 1), n_cal + 1)
    elif rule == "exceedance":
        for k in range(1, n_cal + 1):
            # P(Bin(n_cal, 1 - r) >= k) <= delta
            if float(binom.sf(k - 1, n_cal, 1.0 - r)) <= delta:
                return k
        return n_cal + 1
    raise ValueError(f"Unknown rule: {rule}")


def exact_betabinom_fpr_pass_prob(
    n_cal: int,
    m_hold: int,
    k: int,
    fpr_limit: float = 0.10,
    alpha: float = 0.05,
) -> float:
    """Точная вероятность прохождения Holdout по FPR для непрерывных i.i.d. оценок."""
    if k > n_cal:
        return 0.0
    x_max = max_allowed_fp(m_hold, fpr_limit, alpha)
    if x_max < 0:
        return 0.0
    return float(betabinom.cdf(x_max, m_hold, n_cal + 1 - k, k))


@dataclass
class CalibrationResult:
    blocked: bool
    tau: float
    gamma: float
    n_early: int
    k: int


def calibrate_threshold(
    neg_scores: np.ndarray,
    k: int,
    tie_mode: Literal["strict", "smoothed"] = "strict",
) -> CalibrationResult:
    n = len(neg_scores)
    n_early = int(np.sum(np.isposinf(neg_scores)))
    if k > n or n_early > n - k:
        return CalibrationResult(blocked=True, tau=float("inf"), gamma=0.0, n_early=n_early, k=k)

    s_sorted = np.sort(neg_scores)
    tau = float(s_sorted[k - 1])
    if math.isinf(tau):
        return CalibrationResult(blocked=True, tau=float("inf"), gamma=0.0, n_early=n_early, k=k)

    if tie_mode == "strict":
        return CalibrationResult(blocked=False, tau=tau, gamma=0.0, n_early=n_early, k=k)

    c_gt = int(np.sum(s_sorted > tau))  # автоматически включает n_early (+inf)
    c_eq = int(np.sum(s_sorted == tau))
    gamma = ((n + 1 - k) - c_gt) / (1.0 + c_eq)
    gamma = float(np.clip(gamma, 0.0, 1.0))
    return CalibrationResult(blocked=False, tau=tau, gamma=gamma, n_early=n_early, k=k)


def apply_threshold(
    scores: np.ndarray,
    cal: CalibrationResult,
    rng: np.random.Generator,
) -> np.ndarray:
    if cal.blocked:
        return np.zeros(len(scores), dtype=bool)
    alarms = scores > cal.tau  # +inf > finite tau == True
    if cal.gamma > 0.0:
        eq_mask = scores == cal.tau
        if np.any(eq_mask):
            u = rng.random(int(np.sum(eq_mask)))
            alarms[eq_mask] = u <= cal.gamma
    return alarms


def sample_clustered_scores(
    n_items: int,
    block_size: int,
    icc: float,
    mu_shift: float,
    early_rate: float,
    discrete_levels: Optional[int],
    rng: np.random.Generator,
) -> np.ndarray:
    n_blocks = math.ceil(n_items / block_size)
    u_b = rng.normal(0.0, 1.0, size=n_blocks)
    eps = rng.normal(0.0, 1.0, size=(n_blocks, block_size))
    z = (math.sqrt(icc) * u_b[:, None] + math.sqrt(1.0 - icc) * eps).ravel()[:n_items]
    z = z + mu_shift

    if discrete_levels is not None and discrete_levels >= 2:
        # Отображение в дискретную шкалу [0, discrete_levels - 1]
        # Пороги фиксированы по стандартному нормальному распределению
        edges = np.linspace(-2.0, 2.0, discrete_levels - 1)
        z = np.digitize(z, edges).astype(float)

    if early_rate > 0.0:
        early_mask = rng.random(n_items) < early_rate
        z = np.where(early_mask, float("inf"), z)
    return z


def simulate_joint_acceptance(
    n_cal: int,
    m_hold_neg: int,
    m_hold_pos: int,
    rule: Literal["marginal", "exceedance"] = "marginal",
    q_cal: float = 0.05,
    r: float = 0.10,
    delta: float = 0.05,
    tie_mode: Literal["strict", "smoothed"] = "strict",
    mu_pos: float = 2.0,          # AUC = Phi(mu_pos / sqrt(2)); при 2.0 -> AUC ≈ 0.921
    early_rate_neg: float = 0.0,
    early_rate_pos: float = 0.0,
    block_size: int = 1,
    icc: float = 0.0,
    discrete_levels: Optional[int] = None,
    fpr_limit: float = 0.10,
    tpr_lb_min: float = 0.50,
    n_trials: int = 5000,
    seed: int = 42,
) -> Dict[str, Any]:
    rng = np.random.default_rng(seed)
    k = select_rank(n_cal, rule=rule, q_cal=q_cal, r=r, delta=delta)

    blocked_cnt = 0
    pass_fpr_cnt = 0
    pass_tpr_cnt = 0
    pass_joint_cnt = 0
    emp_fprs: List[float] = []
    emp_tprs: List[float] = []

    for _ in range(n_trials):
        cal_neg = sample_clustered_scores(
            n_cal, block_size, icc, 0.0, early_rate_neg, discrete_levels, rng
        )
        cal = calibrate_threshold(cal_neg, k=k, tie_mode=tie_mode)
        if cal.blocked:
            blocked_cnt += 1
            continue

        hold_neg = sample_clustered_scores(
            m_hold_neg, block_size, icc, 0.0, early_rate_neg, discrete_levels, rng
        )
        hold_pos = sample_clustered_scores(
            m_hold_pos, block_size, icc, mu_pos, early_rate_pos, discrete_levels, rng
        )

        fp = int(np.sum(apply_threshold(hold_neg, cal, rng)))
        tp = int(np.sum(apply_threshold(hold_pos, cal, rng)))

        emp_fprs.append(fp / m_hold_neg)
        emp_tprs.append(tp / m_hold_pos)

        ok_fpr = clopper_pearson_upper(fp, m_hold_neg) <= fpr_limit
        ok_tpr = clopper_pearson_lower(tp, m_hold_pos) >= tpr_lb_min

        if ok_fpr:
            pass_fpr_cnt += 1
        if ok_tpr:
            pass_tpr_cnt += 1
        if ok_fpr and ok_tpr:
            pass_joint_cnt += 1

    return {
        "n_cal": n_cal,
        "m_hold_neg": m_hold_neg,
        "m_hold_pos": m_hold_pos,
        "k": k,
        "tie_mode": tie_mode,
        "blocked_rate": blocked_cnt / n_trials,
        "pass_fpr_rate": pass_fpr_cnt / n_trials,
        "pass_tpr_rate": pass_tpr_cnt / n_trials,
        "pass_joint_rate": pass_joint_cnt / n_trials,
        "mean_fpr_unblocked": float(np.mean(emp_fprs)) if emp_fprs else float("nan"),
        "mean_tpr_unblocked": float(np.mean(emp_tprs)) if emp_tprs else float("nan"),
        "exact_iid_fpr_pass": exact_betabinom_fpr_pass_prob(n_cal, m_hold_neg, k, fpr_limit),
    }


if __name__ == "__main__":
    # 1. Проверка воспроизведения таблицы §8.5 (n=m=300)
    for label, rule, q in [
        ("marginal 10%", "marginal", 0.10),
        ("exceedance r=10%, d=5%", "exceedance", 0.10),
        ("marginal 5%", "marginal", 0.05),
    ]:
        k = select_rank(300, rule=rule, q_cal=q, r=0.10, delta=0.05)
        p_exact = exact_betabinom_fpr_pass_prob(300, 300, k)
        print(f"[§8.5 check] {label:24s} | k={k} | exact P(pass FPR)={p_exact:.4%}")

    # 2. Сравнение асимметричного сплита при бюджете 600 и 800 негативов
    print("\n[Asymmetric split scan, marginal 5%]")
    for total in (600, 800):
        for frac_hold in (0.4, 0.5, 0.6, 0.65):
            m_hold = int(round(total * frac_hold))
            n_cal = total - m_hold
            k = select_rank(n_cal, rule="marginal", q_cal=0.05)
            p_exact = exact_betabinom_fpr_pass_prob(n_cal, m_hold, k)
            x_lim = max_allowed_fp(m_hold)
            print(
                f"total={total} | cal={n_cal:3d}, hold={m_hold:3d} "
                f"(x_max={x_lim:2d}, {x_lim/m_hold:.2%}) | P(pass FPR)={p_exact:.4%}"
            )

    # 3. Сравнение strict vs smoothed при дискретных связках и 2% ранних тревог
    print("\n[Discrete ties (5 levels) + 2% early adverse]")
    for mode in ("strict", "smoothed"):
        res = simulate_joint_acceptance(
            n_cal=300, m_hold_neg=450, m_hold_pos=300,
            rule="marginal", q_cal=0.05, tie_mode=mode,
            mu_pos=2.2, early_rate_neg=0.02, early_rate_pos=0.05,
            discrete_levels=5, tpr_lb_min=0.50, n_trials=3000,
        )
        print(
            f"mode={mode:8s} | blocked={res['blocked_rate']:.2%} | "
            f"pass_FPR={res['pass_fpr_rate']:.2%} | pass_TPR={res['pass_tpr_rate']:.2%} | "
            f"JOINT={res['pass_joint_rate']:.2%} | mean_TPR={res['mean_tpr_unblocked']:.2%}"
        )