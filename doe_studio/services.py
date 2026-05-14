from __future__ import annotations

import itertools
import json
from dataclasses import dataclass
from typing import Callable

import numpy as np
from plotly import graph_objects as go
from plotly.offline import plot
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from sklearn.preprocessing import PolynomialFeatures


@dataclass
class FitArtifact:
    equation_text: str
    r2: float
    coefficient_rows: list[dict]
    predict_fn: Callable[[np.ndarray], np.ndarray]


def parse_factor_lines(factors_text: str) -> list[dict]:
    factors = []
    lines = [ln.strip() for ln in factors_text.strip().splitlines() if ln.strip()]
    if not lines:
        raise ValueError("Please provide at least one factor.")

    for line in lines:
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 4:
            raise ValueError(
                f"Invalid factor line '{line}'. Expected format: Name,Levels,Low,High"
            )

        name = parts[0]
        level_text = parts[1]
        low_text = parts[2]
        high_text = parts[3]

        if not name:
            raise ValueError("Factor name cannot be empty.")
        if not level_text:
            raise ValueError(f"Factor '{name}' is missing Levels.")
        if not low_text:
            raise ValueError(f"Factor '{name}' is missing Low value.")
        if not high_text:
            raise ValueError(f"Factor '{name}' is missing High value.")

        try:
            levels = int(level_text)
        except ValueError as exc:
            raise ValueError(
                f"Factor '{name}' has invalid Levels '{level_text}'. Use an integer >= 2."
            ) from exc

        try:
            low = float(low_text)
        except ValueError as exc:
            raise ValueError(
                f"Factor '{name}' has invalid Low value '{low_text}'."
            ) from exc

        try:
            high = float(high_text)
        except ValueError as exc:
            raise ValueError(
                f"Factor '{name}' has invalid High value '{high_text}'."
            ) from exc

        if levels < 2:
            raise ValueError(f"Factor '{name}' must have at least 2 levels.")
        if low >= high:
            raise ValueError(f"Factor '{name}' requires Low < High.")

        coded_levels = np.linspace(-1.0, 1.0, levels).tolist()
        factors.append(
            {
                "name": name,
                "levels": levels,
                "low": low,
                "high": high,
                "coded_levels": coded_levels,
            }
        )

    return factors


def coded_to_actual(coded_value: float, low: float, high: float) -> float:
    mid = (high + low) / 2.0
    half_range = (high - low) / 2.0
    return float(mid + coded_value * half_range)


def _taguchi_two_level_array(factor_count: int) -> np.ndarray | None:
    l4 = np.array(
        [
            [0, 0, 0],
            [0, 1, 1],
            [1, 0, 1],
            [1, 1, 0],
        ],
        dtype=float,
    )
    l8 = np.array(
        [
            [0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 1, 1, 1, 1],
            [0, 1, 1, 0, 0, 1, 1],
            [0, 1, 1, 1, 1, 0, 0],
            [1, 0, 1, 0, 1, 0, 1],
            [1, 0, 1, 1, 0, 1, 0],
            [1, 1, 0, 0, 1, 1, 0],
            [1, 1, 0, 1, 0, 0, 1],
        ],
        dtype=float,
    )

    if factor_count <= 3:
        arr = l4[:, :factor_count]
    elif factor_count <= 7:
        arr = l8[:, :factor_count]
    else:
        return None

    return np.where(arr == 0, -1.0, 1.0)


def _central_composite_design(n_factors: int) -> np.ndarray:
    if n_factors < 2:
        raise ValueError("Response surface needs at least 2 factors.")

    factorial = np.array(
        list(itertools.product([-1.0, 1.0], repeat=n_factors)), dtype=float
    )

    alpha = float(np.sqrt(n_factors))
    axial_rows = []
    for i in range(n_factors):
        pos = np.zeros(n_factors, dtype=float)
        neg = np.zeros(n_factors, dtype=float)
        pos[i] = alpha
        neg[i] = -alpha
        axial_rows.append(pos)
        axial_rows.append(neg)
    axial = np.array(axial_rows, dtype=float)

    center = np.zeros((4, n_factors), dtype=float)
    return np.vstack([factorial, axial, center])


def _box_behnken_design(n_factors: int) -> np.ndarray:
    if n_factors < 3:
        raise ValueError("Box-Behnken needs at least 3 factors.")

    rows = []
    for i in range(n_factors - 1):
        for j in range(i + 1, n_factors):
            for a in (-1.0, 1.0):
                for b in (-1.0, 1.0):
                    row = np.zeros(n_factors, dtype=float)
                    row[i] = a
                    row[j] = b
                    rows.append(row)

    center = np.zeros((3, n_factors), dtype=float)
    return np.vstack([np.array(rows, dtype=float), center])


def generate_design_matrix(
    method: str, factors: list[dict], rsm_submodel: str = "central_composite"
) -> list[list[float]]:
    n_factors = len(factors)
    if n_factors == 0:
        raise ValueError("No factors provided.")

    if method == "factorial":
        coded_lists = [f["coded_levels"] for f in factors]
        coded_runs = np.array(list(itertools.product(*coded_lists)), dtype=float)

    elif method == "taguchi":
        all_two_level = all(f["levels"] == 2 for f in factors)
        if not all_two_level:
            raise ValueError("Taguchi currently supports only 2-level factors.")
        arr = _taguchi_two_level_array(n_factors)
        if arr is None:
            raise ValueError("Taguchi supports up to 7 factors in this version.")
        coded_runs = arr

    elif method == "response_surface":
        if any(f["levels"] != 2 for f in factors):
            raise ValueError("Response surface requires 2-level factors in this version.")
        if rsm_submodel == "box_behnken":
            coded_runs = _box_behnken_design(n_factors)
        else:
            coded_runs = _central_composite_design(n_factors)

    else:
        raise ValueError(f"Unsupported DOE method: {method}")

    actual_runs = []
    for run in coded_runs:
        row = [
            coded_to_actual(run[idx], factors[idx]["low"], factors[idx]["high"])
            for idx in range(n_factors)
        ]
        actual_runs.append(row)

    return actual_runs


def build_domain_plot_html(
    factors: list[dict],
    matrix: list[list[float]],
    domain_mode: str = "2d",
    factor_x_idx: int = 0,
    factor_y_idx: int = 1,
    factor_z_idx: int = 2,
) -> str:
    x_names = [f["name"] for f in factors]
    arr = np.array(matrix, dtype=float)

    if factor_x_idx == factor_y_idx:
        raise ValueError("Domain plot requires different X and Y factors.")
    if not (0 <= factor_x_idx < arr.shape[1]):
        raise ValueError("Invalid domain X factor.")
    if not (0 <= factor_y_idx < arr.shape[1]):
        raise ValueError("Invalid domain Y factor.")

    if domain_mode == "3d" and arr.shape[1] >= 3:
        if factor_z_idx in (factor_x_idx, factor_y_idx):
            raise ValueError("3D domain plot requires three different factors.")
        if not (0 <= factor_z_idx < arr.shape[1]):
            raise ValueError("Invalid domain Z factor.")

        fig = go.Figure(
            data=[
                go.Scatter3d(
                    x=arr[:, factor_x_idx],
                    y=arr[:, factor_y_idx],
                    z=arr[:, factor_z_idx],
                    mode="markers",
                    marker={"size": 5},
                )
            ]
        )
        fig.update_layout(
            title="Design Domain (3D)",
            scene={
                "xaxis_title": x_names[factor_x_idx],
                "yaxis_title": x_names[factor_y_idx],
                "zaxis_title": x_names[factor_z_idx],
            },
            margin={"l": 0, "r": 0, "t": 40, "b": 0},
        )
    else:
        fig = go.Figure(
            data=[
                go.Scatter(
                    x=arr[:, factor_x_idx],
                    y=arr[:, factor_y_idx] if arr.shape[1] > 1 else np.arange(len(arr)),
                    mode="markers",
                    marker={"size": 8},
                )
            ]
        )
        fig.update_layout(
            title="Design Domain (2D)",
            xaxis_title=x_names[factor_x_idx],
            yaxis_title=x_names[factor_y_idx] if arr.shape[1] > 1 else "Run Index",
            margin={"l": 30, "r": 10, "t": 40, "b": 30},
        )

    return plot(fig, output_type="div", include_plotlyjs=False)


def parse_responses(responses_text: str) -> list[float]:
    cleaned = responses_text.replace(",", " ").replace("\n", " ")
    tokens = [tok.strip() for tok in cleaned.split(" ") if tok.strip()]
    if not tokens:
        raise ValueError("Please input at least one response value.")
    return [float(tok) for tok in tokens]


def fit_regression(
    factors: list[dict],
    matrix: list[list[float]],
    responses: list[float],
    equation_type: str,
    response_name: str = "y",
) -> FitArtifact:
    x = np.array(matrix, dtype=float)
    y = np.array(responses, dtype=float)

    if len(y) != x.shape[0]:
        raise ValueError(
            f"Response count ({len(y)}) does not match number of runs ({x.shape[0]})."
        )

    feature_names = [f["name"] for f in factors]

    if equation_type == "linear":
        model = LinearRegression()
        model.fit(x, y)
        y_pred = model.predict(x)
        r2 = r2_score(y, y_pred)

        terms = [f"{coef:.4f}*{name}" for coef, name in zip(model.coef_, feature_names)]
        equation_text = f"{response_name} = {model.intercept_:.4f} + " + " + ".join(terms)
        coefficient_rows = [
            {"term": name, "coefficient": float(coef)}
            for coef, name in zip(model.coef_, feature_names)
        ]

        def predict_fn(arr: np.ndarray) -> np.ndarray:
            return model.predict(arr)

    elif equation_type == "quadratic":
        poly = PolynomialFeatures(degree=2, include_bias=False)
        x_poly = poly.fit_transform(x)
        model = LinearRegression()
        model.fit(x_poly, y)
        y_pred = model.predict(x_poly)
        r2 = r2_score(y, y_pred)

        terms = [
            f"{coef:.4f}*{name}"
            for coef, name in zip(model.coef_, poly.get_feature_names_out(feature_names))
        ]
        equation_text = f"{response_name} = {model.intercept_:.4f} + " + " + ".join(terms)
        coefficient_rows = [
            {"term": name, "coefficient": float(coef)}
            for coef, name in zip(model.coef_, poly.get_feature_names_out(feature_names))
        ]

        def predict_fn(arr: np.ndarray) -> np.ndarray:
            arr_poly = poly.transform(arr)
            return model.predict(arr_poly)

    elif equation_type == "exponential":
        if np.any(y <= 0):
            raise ValueError("Exponential fit requires all responses to be positive.")
        y_log = np.log(y)
        model = LinearRegression()
        model.fit(x, y_log)
        y_pred = np.exp(model.predict(x))
        r2 = r2_score(y, y_pred)

        terms = [f"{coef:.4f}*{name}" for coef, name in zip(model.coef_, feature_names)]
        equation_text = (
            f"{response_name} = exp({model.intercept_:.4f} + " + " + ".join(terms) + ")"
        )
        coefficient_rows = [
            {"term": name, "coefficient": float(coef)}
            for coef, name in zip(model.coef_, feature_names)
        ]

        def predict_fn(arr: np.ndarray) -> np.ndarray:
            return np.exp(model.predict(arr))

    else:
        raise ValueError(f"Unsupported equation type: {equation_type}")

    return FitArtifact(
        equation_text=equation_text,
        r2=float(r2),
        coefficient_rows=coefficient_rows,
        predict_fn=predict_fn,
    )


def build_response_plot_html(
    factors: list[dict],
    predict_fn: Callable[[np.ndarray], np.ndarray],
    factor_x_idx: int = 0,
    factor_y_idx: int = 1,
    response_name: str = "Response",
) -> str:
    if len(factors) < 2:
        return ""
    if factor_x_idx == factor_y_idx:
        raise ValueError("Surface plot requires two different factors.")
    if factor_x_idx < 0 or factor_x_idx >= len(factors):
        raise ValueError("Invalid X factor selection.")
    if factor_y_idx < 0 or factor_y_idx >= len(factors):
        raise ValueError("Invalid Y factor selection.")

    n_grid = 35
    f1, f2 = factors[factor_x_idx], factors[factor_y_idx]
    x1 = np.linspace(f1["low"], f1["high"], n_grid)
    x2 = np.linspace(f2["low"], f2["high"], n_grid)
    mesh_x, mesh_y = np.meshgrid(x1, x2)

    defaults = np.array([(f["low"] + f["high"]) / 2.0 for f in factors], dtype=float)
    grid_points = []
    for i in range(n_grid):
        for j in range(n_grid):
            row = defaults.copy()
            row[factor_x_idx] = mesh_x[i, j]
            row[factor_y_idx] = mesh_y[i, j]
            grid_points.append(row)
    grid_points = np.array(grid_points)

    z = predict_fn(grid_points).reshape(n_grid, n_grid)

    surface = go.Surface(x=mesh_x, y=mesh_y, z=z, colorscale="Viridis", showscale=False)

    fig = go.Figure(data=[surface])
    fig.update_layout(
        title="Predicted Response Surface",
        scene={
            "xaxis_title": f1["name"],
            "yaxis_title": f2["name"],
            "zaxis_title": response_name,
        },
        margin={"l": 0, "r": 0, "t": 45, "b": 0},
    )

    return plot(fig, output_type="div", include_plotlyjs=False)


def reverse_predict(
    factors: list[dict],
    predict_fn: Callable[[np.ndarray], np.ndarray],
    target_response: float,
    samples: int = 5000,
) -> dict:
    lows = np.array([f["low"] for f in factors], dtype=float)
    highs = np.array([f["high"] for f in factors], dtype=float)

    rand = np.random.default_rng(seed=42)
    points = rand.uniform(low=lows, high=highs, size=(samples, len(factors)))
    preds = predict_fn(points)
    idx = int(np.argmin(np.abs(preds - target_response)))

    best_point = points[idx]
    best_pred = float(preds[idx])
    return {
        "target": float(target_response),
        "predicted": best_pred,
        "absolute_error": float(abs(best_pred - target_response)),
        "settings": [
            {"factor": factors[i]["name"], "value": float(best_point[i])}
            for i in range(len(factors))
        ],
    }


def to_json_text(obj) -> str:
    return json.dumps(obj)
