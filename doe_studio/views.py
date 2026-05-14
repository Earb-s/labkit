from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import DesignForm
from .models import DesignExperiment, RegressionResult
from .services import (
    build_domain_plot_html,
    build_response_plot_html,
    fit_regression,
    generate_design_matrix,
    parse_factor_lines,
    reverse_predict,
    to_json_text,
)


def _build_factors_text_from_table(request, method: str) -> str:
    names = request.POST.getlist("factor_name[]")
    levels = request.POST.getlist("factor_levels[]")
    lows = request.POST.getlist("factor_low[]")
    highs = request.POST.getlist("factor_high[]")

    lines = []
    max_rows = max(len(names), len(levels), len(lows), len(highs))
    for idx in range(max_rows):
        name = names[idx].strip() if idx < len(names) else ""
        level = levels[idx].strip() if idx < len(levels) else ""
        low = lows[idx].strip() if idx < len(lows) else ""
        high = highs[idx].strip() if idx < len(highs) else ""

        if not (name or low or high):
            continue

        if not name:
            raise ValueError(f"Row {idx + 1}: Factor name is required.")
        if not low:
            raise ValueError(f"Row {idx + 1} ({name}): Low value is required.")
        if not high:
            raise ValueError(f"Row {idx + 1} ({name}): High value is required.")

        if method == "response_surface":
            level = "2"
        if not level:
            level = "2"

        lines.append(f"{name},{level},{low},{high}")

    return "\n".join(lines)


def _parse_response_values(raw_values: list[str]) -> list[float]:
    values = []
    for idx, item in enumerate(raw_values, start=1):
        stripped = item.strip()
        if not stripped:
            raise ValueError(f"Response for run {idx} is empty.")
        values.append(float(stripped))
    return values


def index(request):
    if request.method == "POST":
        form = DesignForm(request.POST)
        if form.is_valid():
            try:
                method = form.cleaned_data["method"]
                rsm_submodel = form.cleaned_data.get("rsm_submodel") or "central_composite"
                factors_text = _build_factors_text_from_table(request, method)
                factors = parse_factor_lines(factors_text)
                matrix = generate_design_matrix(method, factors, rsm_submodel)

                if method != "response_surface":
                    rsm_submodel = ""

                design = DesignExperiment.objects.create(
                    name=form.cleaned_data["name"],
                    response_name=form.cleaned_data["response_name"],
                    method=method,
                    factors_json=to_json_text(factors),
                    matrix_json=to_json_text(
                        {
                            "runs": matrix,
                            "rsm_submodel": rsm_submodel,
                        }
                    ),
                )
                messages.success(request, "Design generated successfully.")
                return redirect("doe_studio:design_detail", design_id=design.id)
            except Exception as exc:
                form.add_error(None, str(exc))
    else:
        form = DesignForm()

    return render(
        request,
        "doe_studio/index.html",
        {
            "form": form,
            "table_rows": 6,
        },
    )


def design_detail(request, design_id: int):
    design = get_object_or_404(DesignExperiment, id=design_id)
    factors = design.factors
    matrix_payload = design.matrix
    if isinstance(matrix_payload, dict):
        matrix = matrix_payload.get("runs", [])
        rsm_submodel = matrix_payload.get("rsm_submodel", "")
    else:
        matrix = matrix_payload
        rsm_submodel = ""

    domain_mode_default = "3d" if len(factors) >= 3 else "2d"
    domain_mode = request.GET.get("domain_mode", domain_mode_default)
    domain_x_idx = int(request.GET.get("domain_x", 0))
    domain_y_idx = int(request.GET.get("domain_y", 1 if len(factors) > 1 else 0))
    domain_z_idx = int(request.GET.get("domain_z", 2 if len(factors) > 2 else 0))

    try:
        domain_plot = build_domain_plot_html(
            factors,
            matrix,
            domain_mode=domain_mode,
            factor_x_idx=domain_x_idx,
            factor_y_idx=domain_y_idx,
            factor_z_idx=domain_z_idx,
        )
    except Exception as exc:
        domain_mode = domain_mode_default
        domain_x_idx = 0
        domain_y_idx = 1 if len(factors) > 1 else 0
        domain_z_idx = 2 if len(factors) > 2 else 0
        domain_plot = build_domain_plot_html(
            factors,
            matrix,
            domain_mode=domain_mode,
            factor_x_idx=domain_x_idx,
            factor_y_idx=domain_y_idx,
            factor_z_idx=domain_z_idx,
        )
        messages.warning(request, f"Domain plot selection reset: {exc}")

    response_inputs = [""] * len(matrix)
    matrix_rows = [
        {"run": run, "response": response_inputs[idx]}
        for idx, run in enumerate(matrix)
    ]
    equation_type = "linear"
    target_response = ""
    factor_x_idx = 0
    factor_y_idx = 1 if len(factors) > 1 else 0
    result = None
    response_plot = ""
    reverse_result = None
    factor_options = [{"idx": idx, "name": f["name"]} for idx, f in enumerate(factors)]

    if request.method == "POST":
        try:
            response_inputs = request.POST.getlist("responses[]")
            equation_type = request.POST.get("equation_type", "linear")
            target_response = request.POST.get("target_response", "").strip()
            factor_x_idx = int(request.POST.get("factor_x", factor_x_idx))
            factor_y_idx = int(request.POST.get("factor_y", factor_y_idx))

            responses = _parse_response_values(response_inputs)
            artifact = fit_regression(
                factors=factors,
                matrix=matrix,
                responses=responses,
                equation_type=equation_type,
                response_name=design.response_name,
            )

            response_plot = build_response_plot_html(
                factors,
                artifact.predict_fn,
                factor_x_idx=factor_x_idx,
                factor_y_idx=factor_y_idx,
                response_name=design.response_name,
            )

            if target_response:
                reverse_result = reverse_predict(
                    factors,
                    artifact.predict_fn,
                    float(target_response),
                )

            matrix_rows = [
                {"run": run, "response": response_inputs[idx]}
                for idx, run in enumerate(matrix)
            ]

            RegressionResult.objects.create(
                design=design,
                equation_type=equation_type,
                equation_text=artifact.equation_text,
                r2=artifact.r2,
                coefficients_json=to_json_text(artifact.coefficient_rows),
            )

            result = {
                "equation": artifact.equation_text,
                "r2": artifact.r2,
                "coefficients": artifact.coefficient_rows,
            }
            messages.success(request, "Regression updated. You can change model and re-run.")
        except Exception as exc:
            matrix_rows = [
                {"run": run, "response": response_inputs[idx] if idx < len(response_inputs) else ""}
                for idx, run in enumerate(matrix)
            ]
            messages.error(request, str(exc))

    return render(
        request,
        "doe_studio/design_detail.html",
        {
            "design": design,
            "factors": factors,
            "matrix": matrix,
            "matrix_rows": matrix_rows,
            "domain_plot": domain_plot,
            "rsm_submodel": rsm_submodel,
            "response_inputs": response_inputs,
            "equation_type": equation_type,
            "target_response": target_response,
            "response_name": design.response_name,
            "factor_options": factor_options,
            "domain_mode": domain_mode,
            "domain_x_idx": domain_x_idx,
            "domain_y_idx": domain_y_idx,
            "domain_z_idx": domain_z_idx,
            "factor_x_idx": factor_x_idx,
            "factor_y_idx": factor_y_idx,
            "result": result,
            "response_plot": response_plot,
            "reverse_result": reverse_result,
        },
    )


def analyze_design(request, design_id: int):
    return redirect("doe_studio:design_detail", design_id=design_id)
