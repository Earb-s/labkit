from django import forms


class PackingInputForm(forms.Form):
    MATERIAL_CHOICES = [
        ("rock", "Rock (SG 2.70, β 0.60)"),
        ("limestone", "Limestone (SG 2.70, β 0.60)"),
        ("sand", "Sand (SG 2.65, β 0.63)"),
        ("cement", "Cement (SG 3.15, β 0.56)"),
        ("pfa", "PFA (SG 2.30, β 0.52)"),
        ("silica_fume", "Silica fume (SG 2.20, β 0.42)"),
        ("clay", "Clay (SG 2.60, β 0.35)"),
        ("custom", "Custom (manual rho and beta)"),
    ]

    psd1 = forms.FileField(required=False, label="PSD File 1")
    psd2 = forms.FileField(required=False, label="PSD File 2")
    psd3 = forms.FileField(required=False, label="PSD File 3")
    psd4 = forms.FileField(required=False, label="PSD File 4")

    material_name1 = forms.CharField(required=False, max_length=60, label="Display Name for PSD1")
    material_name2 = forms.CharField(required=False, max_length=60, label="Display Name for PSD2")
    material_name3 = forms.CharField(required=False, max_length=60, label="Display Name for PSD3")
    material_name4 = forms.CharField(required=False, max_length=60, label="Display Name for PSD4")

    material1 = forms.ChoiceField(choices=MATERIAL_CHOICES, initial="sand", label="Material for PSD1")
    material2 = forms.ChoiceField(choices=MATERIAL_CHOICES, initial="rock", label="Material for PSD2")
    material3 = forms.ChoiceField(choices=MATERIAL_CHOICES, initial="cement", label="Material for PSD3")
    material4 = forms.ChoiceField(choices=MATERIAL_CHOICES, initial="pfa", label="Material for PSD4")

    m1 = forms.FloatField(initial=0.25, min_value=0.0, required=False, label="Mass Fraction M1")
    m2 = forms.FloatField(initial=0.25, min_value=0.0, required=False, label="Mass Fraction M2")
    m3 = forms.FloatField(initial=0.25, min_value=0.0, required=False, label="Mass Fraction M3")
    m4 = forms.FloatField(initial=0.25, min_value=0.0, required=False, label="Mass Fraction M4")

    rho1 = forms.FloatField(initial=2.65, min_value=0.0001, label="Density rho1")
    rho2 = forms.FloatField(initial=2.70, min_value=0.0001, label="Density rho2")
    rho3 = forms.FloatField(initial=2.60, min_value=0.0001, label="Density rho3")
    rho4 = forms.FloatField(initial=2.72, min_value=0.0001, label="Density rho4")

    beta1 = forms.FloatField(initial=0.65, min_value=0.0001, max_value=0.9999, label="Beta1")
    beta2 = forms.FloatField(initial=0.72, min_value=0.0001, max_value=0.9999, label="Beta2")
    beta3 = forms.FloatField(initial=0.48, min_value=0.0001, max_value=0.9999, label="Beta3")
    beta4 = forms.FloatField(initial=0.48, min_value=0.0001, max_value=0.9999, label="Beta4")

    def _used_psd_indices(self) -> list[int]:
        """Return PSD slots that are active and contain upload or manual source data."""
        used = []
        for idx in range(1, 5):
            is_active = (self.data.get(f"psd{idx}_active", "1") == "1") if self.data else True
            if not is_active:
                continue

            has_upload = bool(self.files and self.files.get(f"psd{idx}"))
            has_manual = bool((self.data.get(f"manual_psd{idx}", "") if self.data else "").strip())
            if has_upload or has_manual:
                used.append(idx)
        return used

    def clean(self):
        cleaned = super().clean()

        used_indices = self._used_psd_indices()
        if not used_indices:
            return cleaned

        if len(used_indices) == 1:
            # Single component mix does not require manual mass input.
            cleaned[f"m{used_indices[0]}"] = float(cleaned.get(f"m{used_indices[0]}") or 1.0)
            return cleaned

        used_masses = []
        for idx in used_indices:
            mass_key = f"m{idx}"
            mass_val = cleaned.get(mass_key)
            if mass_val is None:
                self.add_error(mass_key, f"Mass fraction M{idx} is required for active PSD {idx}.")
                continue
            used_masses.append(float(mass_val))

        if self.errors:
            return cleaned

        total_mass = sum(used_masses)
        if total_mass <= 0:
            raise forms.ValidationError("Mass fractions for active PSDs must sum to more than 0.")

        return cleaned
