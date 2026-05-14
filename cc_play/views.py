from django.shortcuts import render

from .forms import CcPlayInputForm
from .services import TARGETS, build_dashboard


def _initial_values() -> dict[str, float]:
    form = CcPlayInputForm()
    return {name: field.initial for name, field in form.fields.items()}


def index(request):
    if request.method == 'POST':
        form = CcPlayInputForm(request.POST)
        if form.is_valid():
            values = form.cleaned_data
        else:
            values = _initial_values()
    else:
        values = _initial_values()
        form = CcPlayInputForm(initial=values)

    dashboard = build_dashboard(values)

    return render(
        request,
        'cc_play/index.html',
        {
            'form': form,
            'dashboard': dashboard,
            'target_labels': TARGETS,
        },
    )
