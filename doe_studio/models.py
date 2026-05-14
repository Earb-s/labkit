import json

from django.db import models


class DesignExperiment(models.Model):
    METHOD_FACTORIAL = "factorial"
    METHOD_TAGUCHI = "taguchi"
    METHOD_RSM = "response_surface"

    METHOD_CHOICES = [
        (METHOD_FACTORIAL, "Factorial"),
        (METHOD_TAGUCHI, "Taguchi"),
        (METHOD_RSM, "Response Surface"),
    ]

    name = models.CharField(max_length=200)
    response_name = models.CharField(max_length=100, default="Response")
    method = models.CharField(max_length=32, choices=METHOD_CHOICES)
    factors_json = models.TextField(help_text="Serialized factor definitions")
    matrix_json = models.TextField(help_text="Serialized design matrix")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return f"{self.name} ({self.method})"

    @property
    def factors(self):
        return json.loads(self.factors_json)

    @property
    def matrix(self):
        return json.loads(self.matrix_json)


class RegressionResult(models.Model):
    EQUATION_LINEAR = "linear"
    EQUATION_QUADRATIC = "quadratic"
    EQUATION_EXPONENTIAL = "exponential"

    EQUATION_CHOICES = [
        (EQUATION_LINEAR, "Linear"),
        (EQUATION_QUADRATIC, "Quadratic"),
        (EQUATION_EXPONENTIAL, "Exponential"),
    ]

    design = models.ForeignKey(
        DesignExperiment,
        on_delete=models.CASCADE,
        related_name="regressions",
    )
    equation_type = models.CharField(max_length=32, choices=EQUATION_CHOICES)
    equation_text = models.TextField()
    r2 = models.FloatField()
    coefficients_json = models.TextField(help_text="Serialized coefficient metadata")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return f"{self.design.name} - {self.equation_type}"
