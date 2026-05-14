"""Forms for mixture design application."""

from django import forms
from django.forms import inlineformset_factory
from .models import MixtureDesign, ExperimentResult


class MixtureDesignForm(forms.ModelForm):
    class Meta:
        model = MixtureDesign
        fields = ['name', 'comp1_name', 'comp2_name', 'comp3_name',
                  'comp1_min', 'comp1_max', 'comp2_min', 'comp2_max',
                  'comp3_min', 'comp3_max', 'model_type', 'color_scale']
        widgets = {
            'name':       forms.TextInput(attrs={'class': 'form-control'}),
            'comp1_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Component 1 name', 'maxlength': 50}),
            'comp2_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Component 2 name', 'maxlength': 50}),
            'comp3_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Component 3 name', 'maxlength': 50}),
            'comp1_min':  forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100, 'step': 0.1}),
            'comp1_max':  forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100, 'step': 0.1}),
            'comp2_min':  forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100, 'step': 0.1}),
            'comp2_max':  forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100, 'step': 0.1}),
            'comp3_min':  forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100, 'step': 0.1}),
            'comp3_max':  forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100, 'step': 0.1}),
            'model_type': forms.Select(attrs={'class': 'form-select'}),
            'color_scale':forms.Select(attrs={'class': 'form-select'}),
        }


class ModelSettingsForm(forms.ModelForm):
    """Lightweight form — only model type and color scale, no data fields."""
    class Meta:
        model = MixtureDesign
        fields = ['model_type', 'color_scale']
        widgets = {
            'model_type':  forms.Select(attrs={'class': 'form-select form-select-sm'}),
            'color_scale': forms.Select(attrs={'class': 'form-select form-select-sm'}),
        }


class ComponentNamesForm(forms.ModelForm):
    """Lightweight form — only component names."""
    class Meta:
        model = MixtureDesign
        fields = ['comp1_name', 'comp2_name', 'comp3_name']
        widgets = {
            'comp1_name': forms.TextInput(attrs={'class': 'form-control form-control-sm', 'maxlength': 50}),
            'comp2_name': forms.TextInput(attrs={'class': 'form-control form-control-sm', 'maxlength': 50}),
            'comp3_name': forms.TextInput(attrs={'class': 'form-control form-control-sm', 'maxlength': 50}),
        }


class ExperimentResultForm(forms.ModelForm):
    class Meta:
        model = ExperimentResult
        fields = ['comp1', 'comp2', 'comp3', 'response']
        widgets = {
            'comp1':    forms.NumberInput(attrs={'class': 'form-control form-control-sm experiment-input', 'step': 0.1,  'min': 0, 'max': 100, 'placeholder': '0-100'}),
            'comp2':    forms.NumberInput(attrs={'class': 'form-control form-control-sm experiment-input', 'step': 0.1,  'min': 0, 'max': 100, 'placeholder': '0-100'}),
            'comp3':    forms.NumberInput(attrs={'class': 'form-control form-control-sm experiment-input', 'step': 0.1,  'min': 0, 'max': 100, 'placeholder': '0-100'}),
            'response': forms.NumberInput(attrs={'class': 'form-control form-control-sm experiment-input', 'step': 0.001, 'placeholder': 'Response'}),
        }


ExperimentResultFormSet = inlineformset_factory(
    MixtureDesign, ExperimentResult,
    form=ExperimentResultForm,
    extra=7, can_delete=True,
)
