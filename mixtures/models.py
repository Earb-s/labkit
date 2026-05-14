"""Models for mixture design application."""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class MixtureDesign(models.Model):
    """Store mixture design parameters and results."""
    
    name = models.CharField(max_length=200, default='Untitled Design')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Component names
    comp1_name = models.CharField(max_length=50, default='Component 1')
    comp2_name = models.CharField(max_length=50, default='Component 2')
    comp3_name = models.CharField(max_length=50, default='Component 3')
    
    # Component ranges
    comp1_min = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    comp1_max = models.FloatField(default=100, validators=[MinValueValidator(0), MaxValueValidator(100)])
    comp2_min = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    comp2_max = models.FloatField(default=100, validators=[MinValueValidator(0), MaxValueValidator(100)])
    comp3_min = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    comp3_max = models.FloatField(default=100, validators=[MinValueValidator(0), MaxValueValidator(100)])
    
    # Regression model and visualization options
    model_type = models.CharField(
        max_length=20,
        default='quadratic',
        choices=[
            ('quadratic', 'Quadratic'),
            ('linear', 'Linear'),
            ('cubic', 'Cubic'),
        ]
    )
    color_scale = models.CharField(
        max_length=30,
        default='Viridis',
        choices=[
            ('Viridis', 'Viridis'),
            ('Plasma', 'Plasma'),
            ('Inferno', 'Inferno'),
            ('Magma', 'Magma'),
            ('Cividis', 'Cividis'),
            ('Blues', 'Blues'),
            ('Reds', 'Reds'),
            ('Greens', 'Greens'),
            ('Purples', 'Purples'),
        ]
    )
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        return self.name


class ExperimentResult(models.Model):
    """Store individual experiment results for a design."""
    
    design = models.ForeignKey(MixtureDesign, on_delete=models.CASCADE, related_name='results')
    
    comp1 = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    comp2 = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    comp3 = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    response = models.FloatField()
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.design.name} - ({self.comp1:.1f}, {self.comp2:.1f}, {self.comp3:.1f})"
    
    def clean(self):
        """Validate that composition sums to 100."""
        total = self.comp1 + self.comp2 + self.comp3
        if abs(total - 100) > 0.1:
            raise ValueError(f"Components must sum to 100. Got {total:.1f}")
