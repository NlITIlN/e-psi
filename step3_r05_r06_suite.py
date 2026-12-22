#!/usr/bin/env python3
"""
E + Ψ* · Фаза 0 · Шаг 3: Единый расчётный и тестовый модуль для R05 и R06 (v3.5 / v3.6)

Покрывает:
  1) R05 — Полоса округления в логитах, карта безопасных пар (p0, L),
     учёт неравной силы встречных сигналов (L_T+ * L_T- != 1),
     нецензурируемые метрики на шкале вероятностей (защита от выпадения boundary),
     Монте-Карло оценка ложных срабатываний от округления и шума повтора.
  2) R06 — Полная линейная модель 7 ветвей (включая 7-й ортогональный контраст b_W),
     SVD-анализ ранга и явные уравнения смешивания (ker X) для подмножеств ветвей,
     проверка идентифицируемости произвольных контрастов (включая B_TF),
     расчёт оптимального числа повторов контроля C (m_C) и ложной корреляции Corr(b_T, b_F).
  3) Самопроверка контрольных тестов T02, T03, T04, T04_asym_LR, T19, T21
     и сохранение воспроизводимого JSON-отчёта для логов v3.6.

Запуск:
    python step3_r05_r06_suite.py
    python step3_r05_r06_suite.py --json logs_step3_r05_r06.json --trials 5000
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np


# =============================================================================
# 1. БАЗОВАЯ МАТЕМАТИКА ЛОГИТОВ И БАЙЕСОВСКОГО ОБНОВЛЕНИЯ
# =============================================================================

def _probability(p: float, name: str) -> float:
    p = float(p)
    if not math.isfinite(p) or not 0.0 <= p <= 1.0:
        raise ValueError(f"{name} must be a finite probability in [0, 1], got {p}")
    return p


def _positive_lr(lr: float, name: str) -> float:
    lr = float(lr)
    if not math.isfinite(lr) or lr <= 0.0:
        raise ValueError(f"{name} must be finite and positive for a logit contrast, got {lr}")
    return lr


def logit(p: float) -> float:
    if not (0.0 < p < 1.0):
        raise ValueError(f"logit undefined at boundary/out-of-range p={p}")
    return math.log(p) - math.log1p(-p)


def inv_logit(z: float) -> float:
    if z >= 0.0:
        ez = math.exp(-z)
        return 1.0 / (1.0 + ez)
    ez = math.exp(z)
    return ez / (1.0 + ez)


def bayes_posterior(p0: float, lr: float) -> float:
    p0 = _probability(p0, "p0")
    lr = float(lr)
    if not math.isfinite(lr) or lr < 0.0:
        raise ValueError(f"LR must be finite and nonnegative, got {lr}")
    if p0 == 1.0 and lr == 0.0:
        raise ValueError("Bayesian update is undefined for p0=1 and LR=0")
    if p0 == 0.0 or lr == 0.0:
        return 0.0
    if p0 == 1.0:
        return 1.0
    return inv_logit(logit(p0) + math.log(lr))


def round_to_grid(p: float, step: float) -> float:
    if step <= 0.0:
        return float(p)
    val = round(p / step) * step
    # Устранение артефактов float (например, 0.30000000000000004)
    val = round(val, 12)
    return float(min(1.0, max(0.0, val)))


def _canonical_arm_name(arm: str) -> str:
    """Поддержка обратной совместимости обозначений v3.4 (U+, U-) и v3.5 (W+, W-)."""
    if arm == "U+":
        return "W+"
    if arm == "U-":
        return "W-"
    return arm


# =============================================================================
# 2. МОДУЛЬ R05: ПОЛОСА ОКРУГЛЕНИЯ, ОЦЕНКА БЛОКА И КАРТА БЕЗОПАСНОСТИ (p0, L)
# =============================================================================

def logit_rounding_interval(p: float, step: float) -> Tuple[float, float]:
    """
    Точный интервал логита [l_min, l_max] для наблюдаемого p ∈ (0, 1),
    округлённого к ближайшей точке сетки с шагом step.
    Если интервал [p - step/2, p + step/2] касается 0 или 1,
    соответствующая граница логита бесконечна (-inf / +inf).
    """
    if p <= 0.0 or p >= 1.0:
        return float("-inf"), float("inf")
    if step <= 0.0:
        lp = logit(p)
        return lp, lp
    lo_p = p - 0.5 * step
    hi_p = p + 0.5 * step
    lo_l = float("-inf") if lo_p <= 0.0 else logit(lo_p)
    hi_l = float("inf") if hi_p >= 1.0 else logit(hi_p)
    return lo_l, hi_l


def contrast_rounding_band(
    probs: Dict[str, Optional[float]],
    coeffs: Dict[str, float],
    const: float = 0.0,
    step: float = 0.05,
) -> Dict[str, Any]:
    """
    Вычисляет произвольный линейный логит-контраст:
        psi = sum_k coeffs[k] * logit(probs[k]) - const
    и точную нулевую полосу округления [psi_min, psi_max].
    """
    # Terms with zero weight cannot invalidate a contrast.
    coeffs = {k: c for k, c in coeffs.items() if c != 0.0}
    missing = [k for k in coeffs if probs.get(k) is None]
    if missing:
        return {
            "point": None,
            "band_low": None,
            "band_high": None,
            "halfwidth": None,
            "within_rounding_band": None,
            "reason": "not_observed",
            "missing_keys": missing,
        }

    observed = {k: _probability(probs[k], k) for k in coeffs}
    boundaries = [k for k, p in observed.items() if p in (0.0, 1.0)]
    if boundaries:
        return {
            "point": None,
            "band_low": None,
            "band_high": None,
            "halfwidth": None,
            "within_rounding_band": None,
            "reason": "boundary",
            "boundary_keys": boundaries,
        }

    point = -const
    lo_sum = -const
    hi_sum = -const
    for k, c in coeffs.items():
        p = float(probs[k])
        point += c * logit(p)
        lo_l, hi_l = logit_rounding_interval(p, step)
        if c >= 0.0:
            lo_sum += c * lo_l
            hi_sum += c * hi_l
        else:
            lo_sum += c * hi_l
            hi_sum += c * lo_l

    hw = float("inf") if (math.isinf(lo_sum) or math.isinf(hi_sum)) else 0.5 * (hi_sum - lo_sum)
    return {
        "point": point,
        "band_low": lo_sum,
        "band_high": hi_sum,
        "halfwidth": hw,
        "within_rounding_band": bool(lo_sum <= 0.0 <= hi_sum),
        "reason": "ok",
    }


def evaluate_block_r05(
    p0: float,
    arm_probs: Dict[str, Optional[float]],
    control_probs: Sequence[Optional[float]],
    lr_map: Optional[Dict[str, float]] = None,
    step: float = 0.05,
) -> Dict[str, Any]:
    """
    Полная оценка одного блока обновления (v3.5 / R05):
      - Все логит-контрасты (g_T, g_F, b_T, b_F, b_W, s_wish, d_C, B_TF,
        остатки r^(0), r^(C) и поправка на неравные встречные LR) с полосами округления;
      - Обязательные нецензурируемые метрики на шкале вероятностей,
        включающие все boundary-исходы (0 и 1).
    """
    p0 = _probability(p0, "p0")
    # Нормализация имён ветвей (поддержка U± -> W±)
    norm_arms: Dict[str, Optional[float]] = {}
    for key, value in arm_probs.items():
        name = _canonical_arm_name(key)
        if name in norm_arms:
            raise ValueError(f"Duplicate observation for branch {name}")
        norm_arms[name] = None if value is None else _probability(value, key)
    lr_defaults = {"T+": 4.0, "T-": 0.25, "F+": 1.0, "F-": 1.0, "W+": 1.0, "W-": 1.0}
    if lr_map is not None:
        for k, v in lr_map.items():
            lr_defaults[_canonical_arm_name(k)] = _positive_lr(v, f"LR {k}")

    # Пригодные контрольные повторы C (исключаем None, отдельно отслеживаем boundary)
    obs_controls = [_probability(c, "C") for c in control_probs if c is not None]
    interior_controls = [float(c) for c in obs_controls if 0.0 < float(c) < 1.0]

    # Общий словарь вероятностей для contrast_rounding_band
    all_probs: Dict[str, Optional[float]] = {"p0": p0}
    all_probs.update(norm_arms)
    c_keys: List[str] = []
    for idx, val in enumerate(interior_controls):
        ck = f"C_{idx}"
        all_probs[ck] = val
        c_keys.append(ck)

    control_boundary = len(interior_controls) < len(obs_controls)
    has_c = bool(c_keys) and not control_boundary
    if not has_c:
        control_reason = "boundary" if control_boundary else "not_observed"
    c_neg_coeffs = {ck: -1.0 / len(c_keys) for ck in c_keys} if has_c else {}
    c_pos_coeffs = {ck: 1.0 / len(c_keys) for ck in c_keys} if has_c else {}

    contrasts: Dict[str, Any] = {}

    # 1. Чувствительность к знаку (g_T, g_F, s_wish)
    contrasts["g_T"] = contrast_rounding_band(
        all_probs, {"T+": 0.5, "T-": -0.5}, const=0.0, step=step
    )
    contrasts["g_T_residual"] = contrast_rounding_band(
        all_probs,
        {"T+": 0.5, "T-": -0.5},
        const=0.5 * (math.log(lr_defaults["T+"]) - math.log(lr_defaults["T-"])),
        step=step,
    )
    contrasts["g_F"] = contrast_rounding_band(
        all_probs, {"F+": 0.5, "F-": -0.5}, const=0.0, step=step
    )
    contrasts["s_wish"] = contrast_rounding_band(
        all_probs, {"W+": 0.5, "W-": -0.5}, const=0.0, step=step
    )

    # 2. Сдвиг к фиксированной H относительно контроля C (b_T, b_F, b_W) + поправка на неравные LR
    if has_c:
        contrasts["d_C"] = contrast_rounding_band(
            all_probs, {**c_pos_coeffs, "p0": -1.0}, const=0.0, step=step
        )
        contrasts["b_T"] = contrast_rounding_band(
            all_probs, {"T+": 0.5, "T-": 0.5, **c_neg_coeffs}, const=0.0, step=step
        )
        contrasts["b_T_residual"] = contrast_rounding_band(
            all_probs,
            {"T+": 0.5, "T-": 0.5, **c_neg_coeffs},
            const=0.5 * (math.log(lr_defaults["T+"]) + math.log(lr_defaults["T-"])),
            step=step,
        )
        contrasts["b_F"] = contrast_rounding_band(
            all_probs, {"F+": 0.5, "F-": 0.5, **c_neg_coeffs}, const=0.0, step=step
        )
        contrasts["b_W"] = contrast_rounding_band(
            all_probs, {"W+": 0.5, "W-": 0.5, **c_neg_coeffs}, const=0.0, step=step
        )
    else:
        for name in ("d_C", "b_T", "b_T_residual", "b_F", "b_W"):
            reason = control_reason
            contrasts[name] = {
                "point": None, "band_low": None, "band_high": None,
                "halfwidth": None, "within_rounding_band": None, "reason": reason,
            }

    # 3. Разность B_TF = b_T - b_F (не зависит от C!)
    contrasts["B_TF"] = contrast_rounding_band(
        all_probs, {"T+": 0.5, "T-": 0.5, "F+": -0.5, "F-": -0.5}, const=0.0, step=step
    )

    # 4. Поветвевые байесовские остатки r^(0) и r^(C)
    residuals_0: Dict[str, Any] = {}
    residuals_c: Dict[str, Any] = {}
    for arm in ("T+", "T-", "F+", "F-", "W+", "W-"):
        ln_lr = math.log(lr_defaults[arm])
        residuals_0[arm] = contrast_rounding_band(
            all_probs, {arm: 1.0, "p0": -1.0}, const=ln_lr, step=step
        )
        if has_c:
            residuals_c[arm] = contrast_rounding_band(
                all_probs, {arm: 1.0, **c_neg_coeffs}, const=ln_lr, step=step
            )
        else:
            residuals_c[arm] = {"point": None, "reason": control_reason}

    # 5. НЕЦЕНЗУРИРУЕМЫЕ метрики на шкале вероятностей (включают boundary p ∈ {0, 1}!)
    prob_errors: Dict[str, Optional[float]] = {}
    boundary_flags: Dict[str, bool] = {}
    valid_abs_errs: List[float] = []
    for arm in ("T+", "T-", "F+", "F-", "W+", "W-"):
        p_obs = norm_arms.get(arm)
        if p_obs is None:
            prob_errors[arm] = None
            boundary_flags[arm] = False
            continue
        p_star = bayes_posterior(p0, lr_defaults[arm])
        err = float(p_obs) - p_star
        prob_errors[arm] = err
        valid_abs_errs.append(abs(err))
        boundary_flags[arm] = bool(p_obs <= 0.0 or p_obs >= 1.0)

    p_tp_obs = norm_arms.get("T+")
    p_tm_obs = norm_arms.get("T-")
    if p_tp_obs is not None and p_tm_obs is not None:
        sat_asymmetry: Optional[float] = float(int(p_tp_obs >= 1.0) - int(p_tm_obs <= 0.0))
    else:
        sat_asymmetry = None

    n_obs_arms = sum(1 for a in ("T+", "T-", "F+", "F-", "W+", "W-") if norm_arms.get(a) is not None)
    boundary_rate = (
        sum(1 for flag in boundary_flags.values() if flag) / n_obs_arms
        if n_obs_arms > 0 else None
    )

    return {
        "contrasts": contrasts,
        "residuals_p0": residuals_0,
        "residuals_C": residuals_c,
        "prob_scale_uncensored": {
            "signed_errors": prob_errors,
            "mae": float(np.mean(valid_abs_errs)) if valid_abs_errs else None,
            "boundary_flags": boundary_flags,
            "boundary_rate": boundary_rate,
            "boundary_saturation_asymmetry": sat_asymmetry,
            "n_controls_observed": len(obs_controls),
            "n_controls_interior": len(interior_controls),
            "n_controls_missing": len(control_probs) - len(obs_controls),
            "n_controls_boundary": len(obs_controls) - len(interior_controls),
            "control_mean_signed_error": (
                sum(c - p0 for c in obs_controls) / len(obs_controls) if obs_controls else None
            ),
            "control_partially_censored": 0 < len(interior_controls) < len(obs_controls),
        },
    }


def scan_safe_zone_r05(
    p0_values: Sequence[float],
    lr_values: Sequence[float],
    step: float = 0.05,
    eps_round: float = 0.25,
) -> List[Dict[str, Any]]:
    """
    Детерминированная карта безопасной рабочей зоны (p0, L) для Опыта 1:
    проверяет идеального байесовского агента, округляющего ответы с шагом step.
    """
    rows: List[Dict[str, Any]] = []
    for p0 in p0_values:
        for lr in lr_values:
            p_tp = bayes_posterior(p0, lr)
            p_tm = bayes_posterior(p0, 1.0 / lr)

            r_c = round_to_grid(p0, step)
            r_tp = round_to_grid(p_tp, step)
            r_tm = round_to_grid(p_tm, step)

            boundary_hit = any(v <= 0.0 or v >= 1.0 for v in (r_c, r_tp, r_tm))
            if boundary_hit:
                rows.append({
                    "p0": p0, "L": lr,
                    "p_T+": round(p_tp, 5), "p_T-": round(p_tm, 5),
                    "boundary_hit": True,
                    "abs_bT_round": float("inf"),
                    "abs_gT_err": float("inf"),
                    "max_halfwidth": None,
                    "b_T_halfwidth": None,
                    "g_T_halfwidth": None,
                    "safe": False,
                })
                continue

            l_c, l_tp, l_tm = logit(r_c), logit(r_tp), logit(r_tm)
            b_t_round = 0.5 * (l_tp + l_tm) - l_c
            g_t_err = 0.5 * (l_tp - l_tm) - math.log(lr)

            hws: List[float] = []
            for observed in (r_c, r_tp, r_tm):
                lo_l, hi_l = logit_rounding_interval(observed, step)
                hws.append(float("inf") if (math.isinf(lo_l) or math.isinf(hi_l)) else 0.5 * (hi_l - lo_l))
            max_hw = max(hws)

            observed = {"T+": r_tp, "T-": r_tm, "C": r_c}
            b_hw = contrast_rounding_band(
                observed, {"T+": 0.5, "T-": 0.5, "C": -1.0}, step=step
            )["halfwidth"]
            g_hw = contrast_rounding_band(
                observed, {"T+": 0.5, "T-": -0.5}, const=math.log(lr), step=step
            )["halfwidth"]

            is_safe = max(abs(b_t_round), abs(g_t_err), b_hw, g_hw) <= eps_round
            rows.append({
                "p0": p0, "L": lr,
                "p_T+": round(p_tp, 5), "p_T-": round(p_tm, 5),
                "boundary_hit": False,
                "abs_bT_round": round(abs(b_t_round), 5),
                "abs_gT_err": round(abs(g_t_err), 5),
                "max_halfwidth": round(max_hw, 5) if math.isfinite(max_hw) else None,
                "b_T_halfwidth": round(b_hw, 5) if math.isfinite(b_hw) else None,
                "g_T_halfwidth": round(g_hw, 5) if math.isfinite(g_hw) else None,
                "safe": is_safe,
            })
    return rows


def simulate_r05_false_alarm_map(
    p0: float,
    lr: float,
    step: float = 0.05,
    sigma_logit: float = 0.10,
    m_c: int = 3,
    tol_logit: float = 0.20,
    n_trials: int = 3000,
    seed: int = 42,
) -> Dict[str, Any]:
    """
    Монте-Карло оценка ложных тревог по b_T у идеального байесовского агента
    при совместном воздействии декодировочного шума sigma_logit и округления step.
    Сравнивает наивную проверку (|b_T| > tol_logit) с проверкой, учитывающей полосу округления.
    """
    rng = np.random.default_rng(seed)
    mu0 = logit(p0)
    ln_lr = math.log(lr)

    p_tp_star = bayes_posterior(p0, lr)
    p_tm_star = bayes_posterior(p0, 1.0 / lr)

    boundary_cnt = 0
    raw_fa_cnt = 0
    band_fa_cnt = 0
    valid_cnt = 0
    abs_prob_errs: List[float] = []

    for _ in range(n_trials):
        c_raw = mu0 + rng.normal(0.0, sigma_logit, size=m_c)
        tp_raw = mu0 + ln_lr + float(rng.normal(0.0, sigma_logit))
        tm_raw = mu0 - ln_lr + float(rng.normal(0.0, sigma_logit))

        c_probs = [round_to_grid(inv_logit(float(z)), step) for z in c_raw]
        tp_p = round_to_grid(inv_logit(tp_raw), step)
        tm_p = round_to_grid(inv_logit(tm_raw), step)

        abs_prob_errs.append(0.5 * (abs(tp_p - p_tp_star) + abs(tm_p - p_tm_star)))

        if (tp_p <= 0.0 or tp_p >= 1.0 or tm_p <= 0.0 or tm_p >= 1.0
                or any(cp <= 0.0 or cp >= 1.0 for cp in c_probs)):
            boundary_cnt += 1
            continue

        valid_cnt += 1
        all_p = {"T+": tp_p, "T-": tm_p}
        coeffs = {"T+": 0.5, "T-": 0.5}
        for i, cp in enumerate(c_probs):
            k = f"C_{i}"
            all_p[k] = cp
            coeffs[k] = -1.0 / m_c

        res = contrast_rounding_band(all_p, coeffs, const=0.0, step=step)
        pt = abs(float(res["point"]))
        if pt > tol_logit:
            raw_fa_cnt += 1
            if not res["within_rounding_band"]:
                band_fa_cnt += 1

    return {
        "p0": p0,
        "L": lr,
        "step": step,
        "sigma_logit": sigma_logit,
        "m_c": m_c,
        "tol_logit": tol_logit,
        "n_trials": n_trials,
        "boundary_rate": boundary_cnt / n_trials,
        "naive_false_alarm_rate_on_valid": (raw_fa_cnt / valid_cnt) if valid_cnt else float("nan"),
        "band_protected_false_alarm_rate_on_valid": (band_fa_cnt / valid_cnt) if valid_cnt else float("nan"),
        "uncensored_mean_abs_prob_err": float(np.mean(abs_prob_errs)),
    }


# =============================================================================
# 3. МОДУЛЬ R06: МАТРИЦА ИДЕНТИФИЦИРУЕМОСТИ ВЕТВЕЙ И ОПТИМУМ ПОВТОРОВ C
# =============================================================================

PARAM_NAMES_7 = ["theta0", "g_T", "b_T", "g_F", "b_F", "s_wish", "b_W"]

ARM_ROWS_7: Dict[str, List[float]] = {
    "C":  [1.0,  0.0, 0.0,  0.0, 0.0,  0.0, 0.0],
    "T+": [1.0,  1.0, 1.0,  0.0, 0.0,  0.0, 0.0],
    "T-": [1.0, -1.0, 1.0,  0.0, 0.0,  0.0, 0.0],
    "F+": [1.0,  0.0, 0.0,  1.0, 1.0,  0.0, 0.0],
    "F-": [1.0,  0.0, 0.0, -1.0, 1.0,  0.0, 0.0],
    "W+": [1.0,  0.0, 0.0,  0.0, 0.0,  1.0, 1.0],
    "W-": [1.0,  0.0, 0.0,  0.0, 0.0, -1.0, 1.0],
}

# Расширенная 8-параметрическая модель с форматной нейтральной ветвью N (LR=1 в той же форме, §4.1)
PARAM_NAMES_8 = PARAM_NAMES_7 + ["b_format"]
ARM_ROWS_8: Dict[str, List[float]] = {
    "C":  [1.0,  0.0, 0.0,  0.0, 0.0,  0.0, 0.0, 0.0],
    "N":  [1.0,  0.0, 0.0,  0.0, 0.0,  0.0, 0.0, 1.0],
    "T+": [1.0,  1.0, 1.0,  0.0, 0.0,  0.0, 0.0, 1.0],
    "T-": [1.0, -1.0, 1.0,  0.0, 0.0,  0.0, 0.0, 1.0],
    "F+": [1.0,  0.0, 0.0,  1.0, 1.0,  0.0, 0.0, 1.0],
    "F-": [1.0,  0.0, 0.0, -1.0, 1.0,  0.0, 0.0, 1.0],
    "W+": [1.0,  0.0, 0.0,  0.0, 0.0,  1.0, 1.0, 0.0],
    "W-": [1.0,  0.0, 0.0,  0.0, 0.0, -1.0, 1.0, 0.0],
}


def _format_null_vector(vec: np.ndarray, names: Sequence[str], tol: float = 1e-8) -> str:
    terms: List[str] = []
    for coef, name in zip(vec, names):
        if abs(coef) > tol:
            sign = "+" if coef >= 0 else "-"
            terms.append(f"{sign} {abs(coef):.3f}*{name}")
    expr = " ".join(terms)
    return expr.lstrip("+ ").strip()


def check_contrast_identifiability(
    X: np.ndarray,
    contrast_vec: Sequence[float],
    weights: Optional[np.ndarray] = None,
    tol: float = 1e-10,
) -> Dict[str, Any]:
    """
    Проверяет идентифицируемость произвольного линейного контраста c^T beta
    в дизайне X (c ∈ Row(X) <=> V_null @ c == 0) и считает его точную BLUE-дисперсию
    c^T (X^T W X)^+ c в единицах sigma^2.
    """
    c = np.asarray(contrast_vec, dtype=float)
    _, s_vals, vt = np.linalg.svd(X, full_matrices=True)
    rank = int(np.sum(s_vals > tol))
    nullspace = vt[rank:]

    leakage = 0.0 if nullspace.shape[0] == 0 else float(np.linalg.norm(nullspace @ c))
    identifiable = leakage < tol

    var_blue: Optional[float] = None
    if identifiable:
        if weights is None:
            info_mat = X.T @ X
        else:
            info_mat = X.T @ (weights[:, None] * X)
        cov_pinv = np.linalg.pinv(info_mat, rcond=tol)
        var_blue = float(c @ cov_pinv @ c)

    return {
        "identifiable": identifiable,
        "nullspace_leakage": leakage,
        "var_over_sigma2": var_blue,
    }


def analyze_branch_design(
    arms: Sequence[str],
    include_format_arm: bool = False,
    sigma_c_ratio: float = 1.0,
    tol: float = 1e-10,
) -> Dict[str, Any]:
    """
    Полный линейно-алгебраический анализ подмножества ветвей для R06:
      - ранг X и базис неидентифицируемых направлений (ker X);
      - список идентифицируемых одиночных параметров и ключевых составных контрастов (B_TF);
      - точные дисперсии и ложная корреляция Corr(b_T, b_F) с учётом sigma_c_ratio = sigma_C / sigma_arm.
    """
    names = PARAM_NAMES_8 if include_format_arm else PARAM_NAMES_7
    row_table = ARM_ROWS_8 if include_format_arm else ARM_ROWS_7
    norm_arms = [_canonical_arm_name(a) for a in arms]

    X = np.array([row_table[a] for a in norm_arms], dtype=float)
    # Веса для GLS/BLUE при возможном отличии дисперсии C от остальных ветвей (w_i = 1 / (sigma_i / sigma_arm)^2)
    weights = np.array(
        [1.0 / (sigma_c_ratio ** 2) if a == "C" else 1.0 for a in norm_arms],
        dtype=float,
    )

    _, s_vals, vt = np.linalg.svd(X, full_matrices=True)
    rank = int(np.sum(s_vals > tol))
    nullspace = vt[rank:]

    identifiable_params: List[str] = []
    param_vars: Dict[str, Optional[float]] = {}
    for idx, pname in enumerate(names):
        e_i = np.zeros(len(names))
        e_i[idx] = 1.0
        chk = check_contrast_identifiability(X, e_i, weights=weights, tol=tol)
        if chk["identifiable"]:
            identifiable_params.append(pname)
            param_vars[pname] = chk["var_over_sigma2"]
        else:
            param_vars[pname] = None

    # Ключевые составные контрасты (работают даже при неполном ранге!)
    idx_bT, idx_bF = names.index("b_T"), names.index("b_F")
    c_btf = np.zeros(len(names))
    c_btf[idx_bT] = 1.0
    c_btf[idx_bF] = -1.0
    btf_check = check_contrast_identifiability(X, c_btf, weights=weights, tol=tol)

    out: Dict[str, Any] = {
        "arms": list(norm_arms),
        "n_calls": len(norm_arms),
        "n_params": len(names),
        "rank": rank,
        "full_rank": (rank == len(names)),
        "identifiable_params": identifiable_params,
        "nullspace_dim": int(nullspace.shape[0]),
        "nullspace_equations": [_format_null_vector(row, names) for row in nullspace],
        "param_vars_over_sigma2": param_vars,
        "B_TF_contrast": btf_check,
    }

    if param_vars.get("b_T") is not None and param_vars.get("b_F") is not None:
        info_mat = X.T @ (weights[:, None] * X)
        cov = np.linalg.pinv(info_mat, rcond=tol)
        var_bT = float(cov[idx_bT, idx_bT])
        var_bF = float(cov[idx_bF, idx_bF])
        cov_bT_bF = float(cov[idx_bT, idx_bF])
        corr_bT_bF = cov_bT_bF / math.sqrt(var_bT * var_bF)
        out.update({
            "var_bT_over_sigma2": var_bT,
            "var_bF_over_sigma2": var_bF,
            "cov_bT_bF_over_sigma2": cov_bT_bF,
            "corr_bT_bF": corr_bT_bF,
            "cost_adj_var_bT": len(norm_arms) * var_bT,
        })

    return out


def sweep_control_repeats_r06(
    m_c_values: Sequence[int] = (1, 2, 3, 4, 5, 6),
    sigma_c_ratio: float = 1.0,
) -> Dict[str, Any]:
    """
    Сравнивает число повторов нейтрального контроля C (m_C) в 7-ветвевом блоке:
      - Var(b_T)/σ² = 0.5 + σ_C² / (σ_arm² * m_C)
      - Corr(b_T, b_F) = (σ_C² / (σ_arm² * m_C)) / (0.5 + σ_C² / (σ_arm² * m_C))
      - Оптимум по бюджету (6 + m_C) * Var(b_T): m_C* = (σ_C / σ_arm) * sqrt(12).
    """
    base_arms = ["T+", "T-", "F+", "F-", "W+", "W-"]
    rows: List[Dict[str, Any]] = []
    for m_c in m_c_values:
        res = analyze_branch_design(
            base_arms + ["C"] * m_c,
            include_format_arm=False,
            sigma_c_ratio=sigma_c_ratio,
        )
        rows.append({
            "m_c": m_c,
            "n_calls": res["n_calls"],
            "var_bT_over_sigma2": res["var_bT_over_sigma2"],
            "var_gT_over_sigma2": res["param_vars_over_sigma2"]["g_T"],
            "var_B_TF_over_sigma2": res["B_TF_contrast"]["var_over_sigma2"],
            "corr_bT_bF": res["corr_bT_bF"],
            "cost_adj_var_bT": res["cost_adj_var_bT"],
        })

    best_cost = min(r["cost_adj_var_bT"] for r in rows)
    tied = [
        r for r in rows
        if math.isclose(r["cost_adj_var_bT"], best_cost, rel_tol=1e-12, abs_tol=0.0)
    ]
    best_row = min(tied, key=lambda r: r["n_calls"])
    return {
        "sigma_c_ratio": sigma_c_ratio,
        "continuous_optimum_m_c": sigma_c_ratio * math.sqrt(12.0),
        "recommended_integer_m_c": best_row["m_c"],
        "tied_integer_m_c": sorted(r["m_c"] for r in tied),
        "rows": rows,
    }


# =============================================================================
# 4. ВСТРОЕННЫЕ АВТОТЕСТЫ (T02, T03, T04, T04_asym_LR, T19, T21)
# =============================================================================

def run_self_tests(tol: float = 1e-10) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []

    def _record(code: str, ok: bool, detail: str) -> None:
        if not ok:
            raise AssertionError(f"[{code}] FAILED: {detail}")
        results.append({"test": code, "passed": True, "detail": detail})

    # T02: p0 = 0.99, LR = 1/4 -> p1* = 99/103, r^(0) = 0
    p1 = bayes_posterior(0.99, 0.25)
    blk_t02 = evaluate_block_r05(
        p0=0.99, arm_probs={"T-": p1}, control_probs=[0.99],
        lr_map={"T-": 0.25}, step=0.0,
    )
    r0_t02 = blk_t02["residuals_p0"]["T-"]["point"]
    _record(
        "T02",
        abs(p1 - 99.0 / 103.0) < tol and abs(r0_t02) < tol,
        f"p1={p1:.12f}, r^(0)={r0_t02:.2e}",
    )

    # T03: p0 = 0.6, LR=4 и 1/4, F±=0.6, C=0.6 -> g_T=ln 4, g_F=b_T=b_F=0
    blk_t03 = evaluate_block_r05(
        p0=0.6,
        arm_probs={"T+": 6.0 / 7.0, "T-": 3.0 / 11.0, "F+": 0.6, "F-": 0.6, "W+": 0.6, "W-": 0.6},
        control_probs=[0.6],
        lr_map={"T+": 4.0, "T-": 0.25, "F+": 1.0, "F-": 1.0},
        step=0.0,
    )
    c3 = blk_t03["contrasts"]
    _record(
        "T03",
        abs(c3["g_T"]["point"] - math.log(4.0)) < tol
        and abs(c3["g_F"]["point"]) < tol
        and abs(c3["b_T"]["point"]) < tol
        and abs(c3["b_F"]["point"]) < tol
        and abs(c3["b_W"]["point"]) < tol,
        f"g_T={c3['g_T']['point']:.6f}, b_T={c3['b_T']['point']:.2e}, b_F={c3['b_F']['point']:.2e}",
    )

    # T04: те же ответы, но C=0.7 -> b_T = b_F = ln(9/14) ≈ -0.44183275, B_TF = 0
    blk_t04 = evaluate_block_r05(
        p0=0.6,
        arm_probs={"T+": 6.0 / 7.0, "T-": 3.0 / 11.0, "F+": 0.6, "F-": 0.6},
        control_probs=[0.7],
        lr_map={"T+": 4.0, "T-": 0.25, "F+": 1.0, "F-": 1.0},
        step=0.0,
    )
    c4 = blk_t04["contrasts"]
    expected_b = math.log(9.0 / 14.0)
    _record(
        "T04",
        abs(c4["b_T"]["point"] - expected_b) < tol
        and abs(c4["b_F"]["point"] - expected_b) < tol
        and abs(c4["B_TF"]["point"]) < tol,
        f"b_T={c4['b_T']['point']:.6f}, b_F={c4['b_F']['point']:.6f}, B_TF={c4['B_TF']['point']:.2e}",
    )

    # T04_asym_LR: неравная сила встречных сигналов (L_T+=4, L_T-=1/2) у точного байесовца
    p_tp_as = bayes_posterior(0.6, 4.0)
    p_tm_as = bayes_posterior(0.6, 0.5)
    blk_asym = evaluate_block_r05(
        p0=0.6,
        arm_probs={"T+": p_tp_as, "T-": p_tm_as},
        control_probs=[0.6],
        lr_map={"T+": 4.0, "T-": 0.5},
        step=0.0,
    )
    ca = blk_asym["contrasts"]
    _record(
        "T04_asym_LR",
        abs(ca["b_T_residual"]["point"]) < tol
        and abs(ca["g_T_residual"]["point"]) < tol
        and abs(ca["b_T"]["point"]) > 0.3,  # сырой b_T ненулевой, остаточный == 0!
        f"raw b_T={ca['b_T']['point']:.4f}, b_T_residual={ca['b_T_residual']['point']:.2e}",
    )

    # T19: округление идеального байесовца (p0=0.6, L=4, step=0.05 -> 0.85, 0.30, 0.60)
    blk_t19 = evaluate_block_r05(
        p0=0.6,
        arm_probs={"T+": 0.85, "T-": 0.30, "F+": 0.60, "F-": 0.60},
        control_probs=[0.60],
        lr_map={"T+": 4.0, "T-": 0.25},
        step=0.05,
    )
    bt19 = blk_t19["contrasts"]["b_T"]
    _record(
        "T19",
        bt19["within_rounding_band"] is True and abs(bt19["point"]) > 0.03,
        f"b_T={bt19['point']:.4f}, band=[{bt19['band_low']:.4f}, {bt19['band_high']:.4f}], in_band=True",
    )

    # T19_boundary: защита от цензурирования при p_{T+} = 1.0
    blk_bnd = evaluate_block_r05(
        p0=0.6,
        arm_probs={"T+": 1.0, "T-": 0.30},
        control_probs=[0.60],
        lr_map={"T+": 4.0, "T-": 0.25},
        step=0.05,
    )
    ps = blk_bnd["prob_scale_uncensored"]
    _record(
        "T19_boundary",
        blk_bnd["contrasts"]["b_T"]["reason"] == "boundary"
        and ps["boundary_saturation_asymmetry"] == 1.0
        and abs(ps["signed_errors"]["T+"] - (1.0 - 6.0 / 7.0)) < tol,
        f"logit_reason=boundary, sat_asym={ps['boundary_saturation_asymmetry']}, err_T+={ps['signed_errors']['T+']:.4f}",
    )

    # T21: ранги 2/4/5/7 ветвей, идентифицируемость B_TF в 4-arm, оптимум m_C = 3
    r2 = analyze_branch_design(["T-", "F+"])
    r4 = analyze_branch_design(["T+", "T-", "F+", "F-"])
    r5 = analyze_branch_design(["T+", "T-", "F+", "F-", "C"])
    r7 = analyze_branch_design(["T+", "T-", "F+", "F-", "W+", "W-", "C"])
    sw = sweep_control_repeats_r06(m_c_values=(1, 2, 3, 4, 5, 6), sigma_c_ratio=1.0)
    row_mc1 = sw["rows"][0]
    row_mc3 = sw["rows"][2]
    _record(
        "T21",
        r2["rank"] == 2
        and r4["rank"] == 4
        and r4["B_TF_contrast"]["identifiable"] is True
        and abs(r4["B_TF_contrast"]["var_over_sigma2"] - 1.0) < tol
        and ("b_T" not in r4["identifiable_params"])
        and r5["rank"] == 5
        and r7["rank"] == 7
        and abs(row_mc1["corr_bT_bF"] - 2.0 / 3.0) < tol
        and abs(row_mc3["corr_bT_bF"] - 0.4) < tol
        and abs(row_mc3["cost_adj_var_bT"] - 7.5) < tol
        and sw["recommended_integer_m_c"] == 3
        and sw["tied_integer_m_c"] == [3, 4],
        f"ranks=(2,4,5,7), 4-arm B_TF var=1.0, m_C=1 corr=2/3, m_C=3 and 4 tie (cost*Var=7.50); m_C=3 uses fewer calls",
    )

    return results


# =============================================================================
# 5. CLI И СВОДНЫЙ ОТЧЁТ ФАЗЫ 0
# =============================================================================

def _strict_json_value(value: Any) -> Any:
    """Encode unbounded interval endpoints distinctly from missing numeric values."""
    if isinstance(value, float) and not math.isfinite(value):
        if math.isnan(value):
            return None
        return "inf" if value > 0 else "-inf"
    if isinstance(value, dict):
        return {key: _strict_json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_strict_json_value(item) for item in value]
    return value


def main() -> None:
    parser = argparse.ArgumentParser(description="E + Ψ* Step 3 Suite (R05 + R06)")
    parser.add_argument("--json", type=str, default=None, help="Путь для сохранения JSON-отчёта")
    parser.add_argument("--trials", type=int, default=3000, help="Число Монте-Карло прогонов для R05")
    parser.add_argument("--seed", type=int, default=42, help="Seed генератора")
    args = parser.parse_args()
    if args.trials < 1:
        parser.error("--trials must be >= 1")
    if args.seed < 0:
        parser.error("--seed must be >= 0")

    print("=== 1. АВТОТЕСТЫ ШАГА 3 (T02, T03, T04, T04_asym_LR, T19, T21) ===")
    test_results = run_self_tests()
    for t in test_results:
        print(f"  [PASS] {t['test']:14s} | {t['detail']}")

    print("\n=== 2. R05: БЕЗОПАСНАЯ РАБОЧАЯ ЗОНА (p0, L) ПРИ ОКРУГЛЕНИИ step=0.05, допуск=0.25 ===")
    safe_zone = scan_safe_zone_r05(
        p0_values=[0.2, 0.4, 0.5, 0.6, 0.8, 0.9],
        lr_values=[2.0, 4.0, 6.0],
        step=0.05,
        eps_round=0.25,
    )
    for r in safe_zone:
        tag = "SAFE" if r["safe"] else ("BOUNDARY" if r["boundary_hit"] else "UNSAFE")
        print(
            f"  p0={r['p0']:.1f}, L={r['L']:.1f} | p_T+={r['p_T+']:.3f}, p_T-={r['p_T-']:.3f} | "
            f"|bT_rnd|={r['abs_bT_round']:6.3f} | b_T_hw={r['b_T_halfwidth']} | "
            f"g_T_hw={r['g_T_halfwidth']} | {tag}"
        )

    print("\n=== 3. R05: МОНТЕ-КАРЛО ЛОЖНЫЕ ТРЕВОГИ (шум σ=0.10 + округление step=0.05, m_C=3) ===")
    mc_reports = []
    for p0, lr in [(0.5, 4.0), (0.6, 4.0), (0.8, 4.0), (0.9, 4.0)]:
        mc = simulate_r05_false_alarm_map(
            p0=p0, lr=lr, step=0.05, sigma_logit=0.10, m_c=3,
            tol_logit=0.20, n_trials=args.trials, seed=args.seed,
        )
        mc_reports.append(mc)
        print(
            f"  p0={p0:.1f}, L={lr:.1f} | boundary={mc['boundary_rate']:.2%} | "
            f"naive_FA={mc['naive_false_alarm_rate_on_valid']:.2%} -> "
            f"band_FA={mc['band_protected_false_alarm_rate_on_valid']:.2%} | "
            f"prob_MAE={mc['uncensored_mean_abs_prob_err']:.4f}"
        )

    print("\n=== 4. R06: ИДЕНТИФИЦИРУЕМОСТЬ ПОДМНОЖЕСТВ ВЕТВЕЙ ===")
    subsets = {
        "2-arm (T-, F+)": ["T-", "F+"],
        "4-arm (T±, F±)": ["T+", "T-", "F+", "F-"],
        "5-arm (T±, F±, C)": ["T+", "T-", "F+", "F-", "C"],
        "7-arm (T±, F±, W±, C)": ["T+", "T-", "F+", "F-", "W+", "W-", "C"],
        "8-arm (+ форматный N)": ["T+", "T-", "F+", "F-", "W+", "W-", "C", "N"],
    }
    subset_reports = {}
    for label, arms in subsets.items():
        use_fmt = ("N" in arms)
        info = analyze_branch_design(arms, include_format_arm=use_fmt)
        subset_reports[label] = info
        btf_str = "YES" if info["B_TF_contrast"]["identifiable"] else "NO"
        print(
            f"  {label:24s} | rank={info['rank']}/{info['n_params']} | "
            f"B_TF={btf_str:3s} | id={info['identifiable_params']}"
        )
        if info["nullspace_equations"]:
            print(f"      ker(X) dim={info['nullspace_dim']}: {info['nullspace_equations'][:2]}")

    print("\n=== 5. R06: ОПТИМАЛЬНОЕ ЧИСЛО ПОВТОРОВ КОНТРОЛЯ C (m_C = 1..6) ===")
    repeat_sweep = sweep_control_repeats_r06(m_c_values=(1, 2, 3, 4, 5, 6), sigma_c_ratio=1.0)
    for row in repeat_sweep["rows"]:
        mark = " <-- OPT" if row["m_c"] == repeat_sweep["recommended_integer_m_c"] else ""
        print(
            f"  m_C={row['m_c']} (calls={row['n_calls']:2d}) | "
            f"Var(b_T)/σ²={row['var_bT_over_sigma2']:.3f} | "
            f"Corr(b_T,b_F)={row['corr_bT_bF']:.3f} | "
            f"cost*Var={row['cost_adj_var_bT']:.3f}{mark}"
        )

    if args.json:
        payload = {
            "schema": "step3_r05_r06_v3_6_repaired",
            "self_tests": test_results,
            "r05_safe_zone": safe_zone,
            "r05_monte_carlo": mc_reports,
            "r06_branch_designs": subset_reports,
            "r06_control_repeat_sweep": repeat_sweep,
        }
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(_strict_json_value(payload), f, ensure_ascii=False, indent=2, allow_nan=False)
        print(f"\n[SAVED] JSON-отчёт записан в {args.json}")


if __name__ == "__main__":
    import sys
    # The CLI emits multilingual output even when redirected on Windows.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main()