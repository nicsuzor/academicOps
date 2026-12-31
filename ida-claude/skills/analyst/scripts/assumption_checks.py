"""
Statistical assumption diagnostic utilities.

This module computes quantitative diagnostic indicators, denominators,
declared thresholds, threshold flags, and optional diagnostic figures for:
- Normality (Shapiro-Wilk)
- Homogeneity of variance (Levene)
- Linearity (OLS regression and residuals)
- Outliers (IQR or z-score)
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import numpy as np
import pandas as pd

if TYPE_CHECKING:
    from matplotlib.figure import Figure


def check_normality(
    data: np.ndarray | pd.Series | list[Any],
    name: str = "data",
    alpha: float = 0.05,
    plot: bool = True,
    show: bool = False,
) -> dict[str, Any]:
    """
    Compute Shapiro-Wilk normality diagnostics and optional Q-Q/histogram figure.

    Parameters
    ----------
    data : array-like
        Data to evaluate.
    name : str
        Variable label.
    alpha : float
        Declared threshold for `p_value <= alpha`.
    plot : bool
        Whether to generate a Q-Q plot and histogram figure.
    show : bool
        Whether to call `plt.show()` when `plot=True`.

    Returns
    -------
    dict[str, Any]
        Computed indicators, counts, threshold flag, and optional Figure.
    """
    from scipy import stats

    arr = np.asarray(data, dtype=float)
    missing_mask = np.isnan(arr)
    n_missing = int(np.sum(missing_mask))
    data_clean = arr[~missing_mask]
    n = int(len(data_clean))

    if n < 3:
        statistic = float(np.nan)
        p_value = float(np.nan)
        threshold_flagged = False
    else:
        stat_raw, p_raw = stats.shapiro(data_clean)
        statistic = float(stat_raw)
        p_value = float(p_raw)
        threshold_flagged = bool(p_value <= alpha)

    fig: Figure | None = None
    if plot:
        import matplotlib.pyplot as plt

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

        if n >= 2:
            stats.probplot(data_clean, dist="norm", plot=ax1)
        ax1.set_title(f"Q-Q Plot: {name}")
        ax1.grid(alpha=0.3)

        if n > 0:
            ax2.hist(
                data_clean,
                bins="auto",
                density=True,
                alpha=0.7,
                color="steelblue",
                edgecolor="black",
            )
            mu = float(data_clean.mean())
            sigma = float(data_clean.std())
            if sigma > 0.0:
                x = np.linspace(float(data_clean.min()), float(data_clean.max()), 100)
                ax2.plot(x, stats.norm.pdf(x, mu, sigma), "r-", linewidth=2, label="Normal curve")
                ax2.legend()
        ax2.set_xlabel("Value")
        ax2.set_ylabel("Density")
        ax2.set_title(f"Histogram: {name}")
        ax2.grid(alpha=0.3)

        fig.tight_layout()
        if show:
            plt.show()

    return {
        "test": "Shapiro-Wilk",
        "variable": name,
        "n": n,
        "n_missing": n_missing,
        "statistic": statistic,
        "p_value": p_value,
        "alpha": float(alpha),
        "threshold_flagged": threshold_flagged,
        "figure": fig,
    }


def check_normality_per_group(
    data: pd.DataFrame,
    value_col: str,
    group_col: str,
    alpha: float = 0.05,
    plot: bool = True,
    show: bool = False,
) -> pd.DataFrame:
    """
    Compute Shapiro-Wilk normality diagnostics separately for each group.

    Parameters
    ----------
    data : pd.DataFrame
        Data containing values and group labels.
    value_col : str
        Column name for values to evaluate.
    group_col : str
        Column name for group labels.
    alpha : float
        Declared threshold for `p_value <= alpha`.
    plot : bool
        Whether to generate Q-Q plots for each group.
    show : bool
        Whether to display the figure via `plt.show()` when `plot=True`.

    Returns
    -------
    pd.DataFrame
        Per-group diagnostic indicators with columns:
        `["group", "n", "n_missing", "statistic", "p_value", "alpha", "threshold_flagged"]`.
        `result_df.attrs["figure"]` holds the `Figure | None` (open Q-Q `Figure` when
        `plot=True`, or `None` when `plot=False` or there are no groups).
    """
    from scipy import stats

    columns = [
        "group",
        "n",
        "n_missing",
        "statistic",
        "p_value",
        "alpha",
        "threshold_flagged",
    ]
    groups = data[group_col].unique()
    n_groups = len(groups)
    if n_groups == 0:
        empty_df = pd.DataFrame(columns=columns)
        empty_df.attrs["figure"] = None
        return empty_df

    fig: Figure | None = None
    axes_list: list[Any] = []
    if plot:
        import matplotlib.pyplot as plt

        fig, axes = plt.subplots(1, n_groups, figsize=(5 * n_groups, 4))
        axes_list = [axes] if n_groups == 1 else list(axes)

    results: list[dict[str, Any]] = []
    for idx, group in enumerate(groups):
        mask = data[group_col].isna() if pd.isna(group) else (data[group_col] == group)
        raw_vals = np.asarray(data.loc[mask, value_col], dtype=float)
        missing_mask = np.isnan(raw_vals)
        n_missing = int(np.sum(missing_mask))
        group_clean = raw_vals[~missing_mask]
        n = int(len(group_clean))

        if n < 3:
            stat = float(np.nan)
            p_val = float(np.nan)
            flagged = False
        else:
            stat_raw, p_raw = stats.shapiro(group_clean)
            stat = float(stat_raw)
            p_val = float(p_raw)
            flagged = bool(p_val <= alpha)

        results.append(
            {
                "group": group,
                "n": n,
                "n_missing": n_missing,
                "statistic": stat,
                "p_value": p_val,
                "alpha": float(alpha),
                "threshold_flagged": flagged,
            }
        )

        if plot and fig is not None:
            ax = axes_list[idx]
            if n >= 2:
                stats.probplot(group_clean, dist="norm", plot=ax)
            ax.set_title(f"Q-Q Plot: {group}")
            ax.grid(alpha=0.3)

    if plot and fig is not None:
        import matplotlib.pyplot as plt

        fig.tight_layout()
        if show:
            plt.show()

    result_df = pd.DataFrame(results, columns=columns)
    result_df.attrs["figure"] = fig
    return result_df


def check_homogeneity_of_variance(
    data: pd.DataFrame,
    value_col: str,
    group_col: str,
    alpha: float = 0.05,
    plot: bool = True,
    show: bool = False,
) -> dict[str, Any]:
    """
    Compute Levene's test diagnostics and variance ratio across groups.

    Parameters
    ----------
    data : pd.DataFrame
        Data containing values and group labels.
    value_col : str
        Column name for values.
    group_col : str
        Column name for group labels.
    alpha : float
        Declared threshold for `p_value <= alpha`.
    plot : bool
        Whether to generate box and group-variance plots.
    show : bool
        Whether to call `plt.show()` when `plot=True`.

    Returns
    -------
    dict[str, Any]
        Computed indicators, group counts, threshold flag, and optional Figure.
    """
    from scipy import stats

    group_arrays: list[np.ndarray] = []
    group_counts: dict[Any, int] = {}
    for name, group_df in data.groupby(group_col, sort=False):
        vals = np.asarray(group_df[value_col], dtype=float)
        clean_vals = vals[~np.isnan(vals)]
        group_arrays.append(clean_vals)
        group_counts[name] = int(len(clean_vals))

    n_groups = len(group_arrays)
    if n_groups >= 2 and all(len(g) >= 1 for g in group_arrays):
        stat_raw, p_raw = stats.levene(*group_arrays)
        statistic = float(stat_raw)
        p_value = float(p_raw)
    else:
        statistic = float(np.nan)
        p_value = float(np.nan)

    variances = [float(np.var(g, ddof=1)) if len(g) >= 2 else float(np.nan) for g in group_arrays]
    if variances and not any(np.isnan(v) for v in variances) and min(variances) > 0.0:
        var_ratio = float(max(variances) / min(variances))
    else:
        var_ratio = float(np.nan)

    threshold_flagged = bool(not np.isnan(p_value) and p_value <= alpha)

    fig: Figure | None = None
    if plot:
        import matplotlib.pyplot as plt

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

        if n_groups > 0:
            data.boxplot(column=value_col, by=group_col, ax=ax1)
            fig.suptitle("")
        ax1.set_title("Box Plots by Group")
        ax1.set_xlabel(group_col)
        ax1.set_ylabel(value_col)
        ax1.tick_params(axis="x", rotation=45)

        group_names = [str(name) for name in group_counts]
        ax2.bar(range(len(variances)), variances, color="steelblue", edgecolor="black")
        ax2.set_xticks(range(len(variances)))
        ax2.set_xticklabels(group_names, rotation=45)
        ax2.set_ylabel("Variance")
        ax2.set_title("Variance by Group")
        ax2.grid(alpha=0.3, axis="y")

        fig.tight_layout()
        if show:
            plt.show()

    return {
        "test": "Levene",
        "n_groups": int(n_groups),
        "group_counts": group_counts,
        "statistic": statistic,
        "p_value": p_value,
        "variance_ratio": var_ratio,
        "alpha": float(alpha),
        "threshold_flagged": threshold_flagged,
        "figure": fig,
    }


def check_linearity(
    x: np.ndarray | pd.Series | list[Any],
    y: np.ndarray | pd.Series | list[Any],
    x_name: str = "X",
    y_name: str = "Y",
    plot: bool = True,
    show: bool = False,
) -> dict[str, Any]:
    """
    Compute OLS linearity diagnostics and optional scatter/residual figure.

    Parameters
    ----------
    x : array-like
        Predictor variable.
    y : array-like
        Outcome variable.
    x_name : str
        Name of predictor.
    y_name : str
        Name of outcome.
    plot : bool
        Whether to generate scatter and residual plots.
    show : bool
        Whether to call `plt.show()` when `plot=True`.

    Returns
    -------
    dict[str, Any]
        Regression statistics, counts, and optional Figure.
    """
    from scipy import stats

    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    if x_arr.shape != y_arr.shape:
        msg = "x and y must have the same shape"
        raise ValueError(msg)

    valid_mask = ~(np.isnan(x_arr) | np.isnan(y_arr))
    n_missing = int(np.sum(~valid_mask))
    x_clean = x_arr[valid_mask]
    y_clean = y_arr[valid_mask]
    n = int(len(x_clean))

    if n >= 2 and float(np.ptp(x_clean)) > 0.0:
        slope_raw, intercept_raw, r_raw, p_raw, stderr_raw = stats.linregress(x_clean, y_clean)
        slope = float(slope_raw)  # type: ignore[arg-type]
        intercept = float(intercept_raw)  # type: ignore[arg-type]
        r_value = float(r_raw)  # type: ignore[arg-type]
        r_squared = float(r_value**2)
        p_value = float(p_raw)  # type: ignore[arg-type]
        std_err = float(stderr_raw)  # type: ignore[arg-type]
    else:
        slope = float(np.nan)
        intercept = float(np.nan)
        r_value = float(np.nan)
        r_squared = float(np.nan)
        p_value = float(np.nan)
        std_err = float(np.nan)

    fig: Figure | None = None
    if plot:
        import matplotlib.pyplot as plt

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

        if n > 0:
            ax1.scatter(x_clean, y_clean, alpha=0.6, s=50, edgecolors="black", linewidths=0.5)
        if not np.isnan(slope):
            y_pred = intercept + slope * x_clean
            residuals = y_clean - y_pred
            ax1.plot(
                x_clean, y_pred, "r-", linewidth=2, label=f"y = {intercept:.2f} + {slope:.2f}x"
            )
            ax1.legend()
            ax2.scatter(y_pred, residuals, alpha=0.6, s=50, edgecolors="black", linewidths=0.5)
            ax2.axhline(y=0, color="r", linestyle="--", linewidth=2)

        ax1.set_xlabel(x_name)
        ax1.set_ylabel(y_name)
        ax1.set_title("Scatter Plot with Regression Line")
        ax1.grid(alpha=0.3)

        ax2.set_xlabel("Fitted values")
        ax2.set_ylabel("Residuals")
        ax2.set_title("Residuals vs Fitted Values")
        ax2.grid(alpha=0.3)

        fig.tight_layout()
        if show:
            plt.show()

    return {
        "x": x_name,
        "y": y_name,
        "n": n,
        "n_missing": n_missing,
        "slope": slope,
        "intercept": intercept,
        "r": r_value,
        "r_squared": r_squared,
        "p_value": p_value,
        "std_err": std_err,
        "figure": fig,
    }


def detect_outliers(
    data: np.ndarray | pd.Series | list[Any],
    name: str = "data",
    method: str = "iqr",
    threshold: float = 1.5,
    plot: bool = True,
    show: bool = False,
) -> dict[str, Any]:
    """
    Compute outlier detection indicators using the IQR or z-score method.

    Parameters
    ----------
    data : array-like
        Data to evaluate.
    name : str
        Variable label.
    method : str
        Detection method: `'iqr'` or `'zscore'`.
    threshold : float
        Threshold multiplier for the selected method.
    plot : bool
        Whether to generate box and index-scatter figures.
    show : bool
        Whether to call `plt.show()` when `plot=True`.

    Returns
    -------
    dict[str, Any]
        Outlier counts, rates, bounds, indices, values, threshold flag, and optional Figure.
    """
    if method not in ("iqr", "zscore"):
        msg = "method must be 'iqr' or 'zscore'"
        raise ValueError(msg)

    arr = np.asarray(data, dtype=float)
    missing_mask = np.isnan(arr)
    n_missing = int(np.sum(missing_mask))
    data_clean = arr[~missing_mask]
    n = int(len(data_clean))

    lower_bound: float | None
    upper_bound: float | None

    if n == 0:
        lower_bound = None
        upper_bound = None
        outlier_mask = np.zeros(0, dtype=bool)
        outlier_indices = np.array([], dtype=int)
        outlier_values = np.array([], dtype=float)
        n_outliers = 0
        outlier_rate = float(np.nan)
        pct_outliers = float(np.nan)
    else:
        if method == "iqr":
            q1 = float(np.percentile(data_clean, 25))
            q3 = float(np.percentile(data_clean, 75))
            iqr = q3 - q1
            lower_bound = float(q1 - threshold * iqr)
            upper_bound = float(q3 + threshold * iqr)
            outlier_mask = (data_clean < lower_bound) | (data_clean > upper_bound)
        else:
            mean = float(data_clean.mean())
            std = float(data_clean.std())
            if std == 0.0:
                outlier_mask = np.zeros(n, dtype=bool)
            else:
                z_scores = np.abs((data_clean - mean) / std)
                outlier_mask = z_scores > threshold
            lower_bound = float(mean - threshold * std)
            upper_bound = float(mean + threshold * std)

        outlier_indices = np.where(outlier_mask)[0]
        outlier_values = data_clean[outlier_mask]
        n_outliers = int(len(outlier_indices))
        outlier_rate = float(n_outliers / n)
        pct_outliers = float(outlier_rate * 100.0)

    fig: Figure | None = None
    if plot:
        import matplotlib.pyplot as plt

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

        if n > 0:
            bp = ax1.boxplot(data_clean, vert=True, patch_artist=True)
            bp["boxes"][0].set_facecolor("steelblue")

            x_coords = np.arange(n)
            ax2.scatter(
                x_coords[~outlier_mask],
                data_clean[~outlier_mask],
                alpha=0.6,
                s=50,
                color="steelblue",
                label="Within bounds",
                edgecolors="black",
                linewidths=0.5,
            )
            if n_outliers > 0:
                ax2.scatter(
                    x_coords[outlier_mask],
                    data_clean[outlier_mask],
                    alpha=0.8,
                    s=100,
                    color="red",
                    label="Flagged",
                    marker="D",
                    edgecolors="black",
                    linewidths=0.5,
                )
            if lower_bound is not None:
                ax2.axhline(
                    y=lower_bound,
                    color="orange",
                    linestyle="--",
                    linewidth=1.5,
                    label="Bounds",
                )
            if upper_bound is not None:
                ax2.axhline(y=upper_bound, color="orange", linestyle="--", linewidth=1.5)
            ax2.legend()

        ax1.set_ylabel("Value")
        ax1.set_title(f"Box Plot: {name}")
        ax1.grid(alpha=0.3, axis="y")

        ax2.set_xlabel("Index")
        ax2.set_ylabel("Value")
        ax2.set_title(f"Outlier Detection: {name}")
        ax2.grid(alpha=0.3)

        fig.tight_layout()
        if show:
            plt.show()

    return {
        "variable": name,
        "method": method,
        "threshold": float(threshold),
        "n": n,
        "n_missing": n_missing,
        "n_outliers": n_outliers,
        "outlier_rate": outlier_rate,
        "pct_outliers": pct_outliers,
        "lower_bound": lower_bound,
        "upper_bound": upper_bound,
        "outlier_indices": outlier_indices.tolist(),
        "outlier_values": outlier_values.tolist(),
        "threshold_flagged": bool(n_outliers > 0),
        "figure": fig,
    }


def comprehensive_assumption_check(
    data: pd.DataFrame,
    value_col: str,
    group_col: str | None = None,
    alpha: float = 0.05,
    outlier_method: str = "iqr",
    outlier_threshold: float = 1.5,
    plot: bool = True,
    show: bool = False,
) -> dict[str, Any]:
    """
    Compute assumption diagnostic indicators across outlier, normality, and variance checks.

    Parameters
    ----------
    data : pd.DataFrame
        Input data table.
    value_col : str
        Column name for dependent variable.
    group_col : str | None, optional
        Column name for grouping variable, if applicable.
    alpha : float
        Declared significance threshold.
    outlier_method : str
        Outlier detection method passed to `detect_outliers`.
    outlier_threshold : float
        Outlier threshold passed to `detect_outliers`.
    plot : bool
        Whether to generate diagnostic figures.
    show : bool
        Whether to call `plt.show()` when `plot=True`.

    Returns
    -------
    dict[str, Any]
        Structured indicator blocks keyed by check name.
    """
    results: dict[str, Any] = {
        "value_col": value_col,
        "group_col": group_col,
        "alpha": float(alpha),
        "outliers": detect_outliers(
            data[value_col],  # type: ignore[arg-type]
            name=value_col,
            method=outlier_method,
            threshold=outlier_threshold,
            plot=plot,
            show=show,
        ),
    }

    if group_col is not None:
        normality_results = check_normality_per_group(
            data, value_col, group_col, alpha=alpha, plot=plot, show=show
        )
        results["normality_per_group"] = normality_results
        results["normality_per_group_figure"] = normality_results.attrs.get("figure")
        results["homogeneity"] = check_homogeneity_of_variance(
            data, value_col, group_col, alpha=alpha, plot=plot, show=show
        )
    else:
        results["normality"] = check_normality(
            data[value_col],  # type: ignore[arg-type]
            name=value_col,
            alpha=alpha,
            plot=plot,
            show=show,
        )

    return results


if __name__ == "__main__":
    rng = np.random.default_rng(42)
    group_a = rng.normal(75, 8, 50)
    group_b = rng.normal(68, 10, 50)

    df = pd.DataFrame(
        {"score": np.concatenate([group_a, group_b]), "group": ["A"] * 50 + ["B"] * 50}
    )

    indicators = comprehensive_assumption_check(
        df, value_col="score", group_col="group", alpha=0.05, plot=False
    )
    print("outliers:", {k: v for k, v in indicators["outliers"].items() if k != "figure"})
    print("normality_per_group:\n", indicators["normality_per_group"].to_string(index=False))
    print("homogeneity:", {k: v for k, v in indicators["homogeneity"].items() if k != "figure"})
