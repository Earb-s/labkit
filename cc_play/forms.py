from django import forms


class CcPlayInputForm(forms.Form):
    cc_quartz = forms.FloatField(min_value=1, max_value=55, initial=17, label='CC Quartz')
    cc_hematite = forms.FloatField(min_value=0, max_value=8, initial=4, label='CC Hematite')
    cc_magnetite = forms.FloatField(min_value=0.0, max_value=1.4, initial=0.5, label='CC Magnetite')
    cc_microcline = forms.FloatField(min_value=0.0, max_value=5.0, initial=1.4, label='CC Microcline')
    cc_anorthite = forms.FloatField(min_value=0, max_value=13, initial=2, label='CC Anorthite')
    cc_anorthoclase = forms.FloatField(min_value=0, max_value=4, initial=1, label='CC Anorthoclase')
    cc_muscovite = forms.FloatField(min_value=0, max_value=20, initial=4, label='CC Muscovite')
    cc_amorphous = forms.FloatField(min_value=40, max_value=90, initial=66, label='CC Amorphous')
    percent_ck = forms.FloatField(min_value=13, max_value=70, initial=35, label='Percent CK')
    vmd = forms.FloatField(min_value=5, max_value=20, initial=16, label='VMD')

    _slider_attrs = {
        'cc_quartz': {'step': '1'},
        'cc_hematite': {'step': '1'},
        'cc_magnetite': {'step': '0.1'},
        'cc_microcline': {'step': '0.2'},
        'cc_anorthite': {'step': '1'},
        'cc_anorthoclase': {'step': '1'},
        'cc_muscovite': {'step': '1'},
        'cc_amorphous': {'step': '2'},
        'percent_ck': {'step': '1'},
        'vmd': {'step': '1'},
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            attrs = {
                'type': 'range',
                'class': 'slider-input',
                'min': str(field.min_value),
                'max': str(field.max_value),
                'value': str(field.initial),
                'data-value-id': f'{name}_value',
            }
            attrs.update(self._slider_attrs.get(name, {}))
            field.widget = forms.NumberInput(attrs=attrs)
