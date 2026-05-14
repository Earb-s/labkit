"""Django admin configuration for mixtures app."""

from django.contrib import admin
from .models import MixtureDesign, ExperimentResult


class ExperimentResultInline(admin.TabularInline):
    """Inline admin for experiment results."""
    model = ExperimentResult
    extra = 0
    fields = ['comp1', 'comp2', 'comp3', 'response']


@admin.register(MixtureDesign)
class MixtureDesignAdmin(admin.ModelAdmin):
    """Admin interface for MixtureDesign."""
    list_display = ['name', 'model_type', 'color_scale', 'updated_at']
    list_filter = ['model_type', 'color_scale', 'updated_at']
    search_fields = ['name']
    inlines = [ExperimentResultInline]
    fieldsets = (
        ('Basic Info', {
            'fields': ['name']
        }),
        ('Component 1 Range', {
            'fields': ['comp1_min', 'comp1_max']
        }),
        ('Component 2 Range', {
            'fields': ['comp2_min', 'comp2_max']
        }),
        ('Component 3 Range', {
            'fields': ['comp3_min', 'comp3_max']
        }),
        ('Analysis Options', {
            'fields': ['model_type', 'color_scale']
        }),
    )


@admin.register(ExperimentResult)
class ExperimentResultAdmin(admin.ModelAdmin):
    """Admin interface for ExperimentResult."""
    list_display = ['design', 'comp1', 'comp2', 'comp3', 'response', 'created_at']
    list_filter = ['design', 'created_at']
    search_fields = ['design__name']
    readonly_fields = ['created_at']
