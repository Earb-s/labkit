from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("doe_studio", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="designexperiment",
            name="response_name",
            field=models.CharField(default="Response", max_length=100),
        ),
    ]
