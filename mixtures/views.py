"""Views for mixture design application."""

import numpy as np
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.template.loader import select_template
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from scipy.interpolate import griddata
from scipy.spatial import Delaunay
import plotly.graph_objects as go

from .models import MixtureDesign, ExperimentResult
from .forms import MixtureDesignForm, ExperimentResultFormSet, ModelSettingsForm, ComponentNamesForm


# ── Single-design home ────────────────────────────────────────────────────────

def home_view(request):
    """Always redirect to the one and only design, creating it if needed."""
    design = MixtureDesign.objects.first()
    if design is None:
        design = MixtureDesign.objects.create(name='Mixture Design')
    return redirect('mixtures:design_detail', pk=design.pk)


def design_detail_view(request, pk):
    """Main working page: results table + plot + model settings."""
    design = get_object_or_404(MixtureDesign, pk=pk)

    # ── POST: save results ────────────────────────────────────────────────
    if request.method == 'POST' and 'save_results' in request.POST:
        formset = ExperimentResultFormSet(request.POST, instance=design)
        if formset.is_valid():
            formset.save()
            messages.success(request, 'Results saved.')
            return redirect('mixtures:design_detail', pk=pk)
        model_form = ModelSettingsForm(instance=design)
        names_form = ComponentNamesForm(instance=design)

    # ── POST: update model/color only ─────────────────────────────────────
    elif request.method == 'POST' and 'update_model' in request.POST:
        model_form = ModelSettingsForm(request.POST, instance=design)
        if model_form.is_valid():
            model_form.save()
            messages.success(request, 'Model updated.')
            return redirect('mixtures:design_detail', pk=pk)
        formset = ExperimentResultFormSet(instance=design)
        names_form = ComponentNamesForm(instance=design)

    # ── POST: update component names ──────────────────────────────────────
    elif request.method == 'POST' and 'update_names' in request.POST:
        names_form = ComponentNamesForm(request.POST, instance=design)
        if names_form.is_valid():
            names_form.save()
            messages.success(request, 'Component names updated.')
            return redirect('mixtures:design_detail', pk=pk)
        formset = ExperimentResultFormSet(instance=design)
        model_form = ModelSettingsForm(instance=design)

    # ── POST: reset all data ──────────────────────────────────────────────
    elif request.method == 'POST' and 'reset_data' in request.POST:
        design.results.all().delete()
        messages.success(request, 'All results cleared.')
        return redirect('mixtures:design_detail', pk=pk)

    # ── GET ───────────────────────────────────────────────────────────────
    else:
        formset   = ExperimentResultFormSet(instance=design)
        model_form = ModelSettingsForm(instance=design)
        names_form = ComponentNamesForm(instance=design)

    # Generate plot + equation info
    results   = design.results.all()
    plot_html = None
    eq_info   = None
    if results.exists():
        plot_html, eq_info = generate_ternary_plot(design, results)

    template_name = select_template([
        'mixtures/design_detail.html',
        'design_detail.html',
    ]).template.name

    return render(request, template_name, {
        'design':     design,
        'formset':    formset,
        'model_form': model_form,
        'names_form': names_form,
        'plot_html':  plot_html,
        'eq_info':    eq_info,
    })


# ── Plot generation ───────────────────────────────────────────────────────────

def generate_ternary_plot(design, results):
    """Return (plot_html, eq_info_dict) or (error_html, None)."""

    compositions = np.array([[r.comp1, r.comp2, r.comp3] for r in results])
    responses    = np.array([r.response for r in results])

    if len(responses) < 3:
        return None, None

    try:
        sqrt3_2 = np.sqrt(3) / 2

        def comp_to_xy(comp):
            c = comp / 100.0
            return c[:, 1] + c[:, 2] * 0.5, c[:, 2] * sqrt3_2

        def xy_to_comp(tx, ty):
            c3 = ty / sqrt3_2 * 100
            c2 = tx * 100 - c3 * 0.5
            c1 = 100 - c2 - c3
            return c1, c2, c3

        data_x, data_y = comp_to_xy(compositions)

        # ── Convex hull of data in 2D ternary space ────────────────────────
        # Delaunay on actual data points — used to mask grid to data domain
        data_tri = Delaunay(np.column_stack([data_x, data_y]))

        def in_data_hull(gx, gy):
            """True for grid points inside the convex hull of the data."""
            return data_tri.find_simplex(np.column_stack([gx, gy])) >= 0


        model_type = design.model_type

        if model_type in ('linear', 'quadratic', 'cubic'):
            degree = {'linear': 1, 'quadratic': 2, 'cubic': 3}[model_type]
            poly  = PolynomialFeatures(degree=degree, include_bias=True)
            X_fit = poly.fit_transform(compositions[:, :2])
            model = LinearRegression().fit(X_fit, responses)
            y_pred_train = model.predict(X_fit)
            r2   = r2_score(responses, y_pred_train)

            # Build grid predictions
            n = 120
            xi = np.linspace(0.0, 1.0, n)
            yi = np.linspace(0.0, sqrt3_2, n)
            XI, YI = np.meshgrid(xi, yi)
            c1g, c2g, c3g = xy_to_comp(XI.ravel(), YI.ravel())
            in_simplex = (c1g >= -0.5) & (c2g >= -0.5) & (c3g >= -0.5)
            in_hull    = in_data_hull(XI.ravel(), YI.ravel())
            Z_flat = model.predict(poly.transform(np.column_stack([c1g, c2g])))
            Z_flat = np.where(in_simplex & in_hull, Z_flat, np.nan)
            ZI = Z_flat.reshape(n, n)

            # Build equation string
            coef  = model.coef_
            inter = model.intercept_
            names = poly.get_feature_names_out(['x1', 'x2'])
            terms = [f"{inter:.4f}"]
            for c, nm in zip(coef, names):
                if nm == '1':
                    continue
                sign = '+' if c >= 0 else '-'
                terms.append(f"{sign} {abs(c):.4f}·{nm}")
            equation = "ŷ = " + " ".join(terms)

        else:  # interpolation fallback
            n = 120
            xi = np.linspace(0.0, 1.0, n)
            yi = np.linspace(0.0, sqrt3_2, n)
            XI, YI = np.meshgrid(xi, yi)
            c1g, c2g, c3g = xy_to_comp(XI.ravel(), YI.ravel())
            in_simplex = (c1g >= -0.5) & (c2g >= -0.5) & (c3g >= -0.5)
            in_hull    = in_data_hull(XI.ravel(), YI.ravel())
            Z_flat = griddata(
                np.column_stack([data_x, data_y]), responses,
                np.column_stack([XI.ravel(), YI.ravel()]),
                method='linear', fill_value=np.nan,
            )
            Z_flat = np.where(in_simplex & in_hull, Z_flat, np.nan)
            ZI     = Z_flat.reshape(n, n)
            r2     = float('nan')
            equation = 'Linear spatial interpolation (no parametric equation)'

        eq_info = {
            'equation': equation,
            'r2':       None if np.isnan(r2) else round(float(r2), 4),
            'n':        len(responses),
            'model':    design.get_model_type_display(),
        }

        # ── Plotly figure ─────────────────────────────────────────────────
        fig = go.Figure()

        fig.add_trace(go.Contour(
            x=xi.tolist(), y=yi.tolist(), z=ZI.tolist(),
            colorscale=design.color_scale,
            colorbar=dict(title='Response', thickness=14, len=0.75, x=1.01),
            contours=dict(showlines=True, showlabels=True, labelfont=dict(size=9)),
            line=dict(width=0.8, color='rgba(0,0,0,0.35)'),
            opacity=0.87, connectgaps=False,
            hovertemplate='Response: %{z:.3f}<extra></extra>',
            name='Surface',
        ))

        fig.add_trace(go.Scatter(
            x=data_x.tolist(), y=data_y.tolist(), mode='markers',
            marker=dict(size=13, color=responses.tolist(),
                        colorscale=design.color_scale, showscale=False,
                        line=dict(color='black', width=2), symbol='diamond'),
            text=[f"Comp1: {c[0]:.1f}%<br>Comp2: {c[1]:.1f}%<br>Comp3: {c[2]:.1f}%<br>Response: {r:.4f}"
                  for c, r in zip(compositions, responses)],
            hovertemplate='%{text}<extra></extra>',
            name='Data Points',
        ))

        # Triangle outline
        fig.add_trace(go.Scatter(
            x=[0.0, 1.0, 0.5, 0.0], y=[0.0, 0.0, sqrt3_2, 0.0],
            mode='lines', line=dict(color='black', width=2.5),
            hoverinfo='skip', showlegend=False,
        ))

        fig.update_layout(
            autosize=True,
            height=450,
            margin=dict(l=5, r=5, t=45, b=35),
            template='plotly_white',
            legend=dict(orientation='h', y=-0.05, x=0.5, xanchor='center'),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False,
                       range=[-0.12, 1.12]),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False,
                       range=[-0.12, sqrt3_2 + 0.14],
                       scaleanchor='x', scaleratio=1),
            annotations=[
                dict(x=-0.07, y=-0.07, text='<b>Comp 1</b>', showarrow=False, font=dict(size=12)),
                dict(x=1.07,  y=-0.07, text='<b>Comp 2</b>', showarrow=False, font=dict(size=12)),
                dict(x=0.5,   y=sqrt3_2+0.09, text='<b>Comp 3</b>', showarrow=False, font=dict(size=12)),
            ],
        )

        plot_html = fig.to_html(include_plotlyjs='cdn', div_id='ternary-plot',
                                config={'responsive': True})
        return plot_html, eq_info

    except Exception as exc:
        err = f'<div class="alert alert-danger"><strong>Plot error:</strong> {exc}</div>'
        return err, None


# ── API ───────────────────────────────────────────────────────────────────────

def api_validate_composition(request):
    comp1 = float(request.GET.get('comp1', 0))
    comp2 = float(request.GET.get('comp2', 0))
    comp3 = float(request.GET.get('comp3', 0))
    total = comp1 + comp2 + comp3
    valid = abs(total - 100) < 0.1
    return JsonResponse({
        'valid': valid, 'total': round(total, 2),
        'message': f'Sum: {total:.2f}%' + (' ✓' if valid else ' (must be 100%)'),
    })



