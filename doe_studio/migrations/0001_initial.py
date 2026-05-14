from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="DesignExperiment",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("name", models.CharField(max_length=200)),
                (
                    "method",
                    models.CharField(
                        choices=[
                            ("factorial", "Factorial"),
                            ("taguchi", "Taguchi"),
                            ("response_surface", "Response Surface"),
                        ],
                        max_length=32,
                    ),
                ),
                (
                    "factors_json",
                    models.TextField(help_text="Serialized factor definitions"),
                ),
                ("matrix_json", models.TextField(help_text="Serialized design matrix")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ("-created_at",)},
        ),
        migrations.CreateModel(
            name="RegressionResult",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "equation_type",
                    models.CharField(
                        choices=[
                            ("linear", "Linear"),
                            ("quadratic", "Quadratic"),
                            ("exponential", "Exponential"),
                        ],
                        max_length=32,
                    ),
                ),
                ("equation_text", models.TextField()),
                ("r2", models.FloatField()),
                (
                    "coefficients_json",
                    models.TextField(help_text="Serialized coefficient metadata"),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "design",
                    models.ForeignKey(
                        on_delete=models.deletion.CASCADE,
                        related_name="regressions",
                        to="doe_studio.designexperiment",
                    ),
                ),
            ],
            options={"ordering": ("-created_at",)},
        ),
    ]
