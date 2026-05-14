from django import forms

from .models import DesignExperiment, RegressionResult


class DesignForm(forms.Form):
    name = forms.CharField(max_length=200)
    response_name = forms.CharField(max_length=100, initial="Response")
    method = forms.ChoiceField(choices=DesignExperiment.METHOD_CHOICES)
    rsm_submodel = forms.ChoiceField(
        choices=[
            ("central_composite", "Central Composite"),
            ("box_behnken", "Box-Behnken"),
        ],
        required=False,
        initial="central_composite",
        help_text="Used only when method is Response Surface.",
    )


class AnalysisForm(forms.Form):
    equation_type = forms.ChoiceField(choices=RegressionResult.EQUATION_CHOICES)
    responses_text = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 6}),
        help_text="Measured responses, separated by comma/newline/space",
    )
    target_response = forms.FloatField(required=False)
