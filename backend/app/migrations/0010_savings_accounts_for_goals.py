import django.db.models.deletion
from django.db import migrations, models


def link_existing_goals(apps, schema_editor):
    alias = schema_editor.connection.alias
    goals = apps.get_model("app", "MetaFinanceira").objects.using(alias)
    savings = apps.get_model("app", "Poupanca").objects.using(alias)
    for goal in goals.all().iterator():
        account = savings.create(usuario_id=goal.usuario_id, nome=goal.nome[:100])
        goals.filter(pk=goal.pk).update(conta_id=account.pk)


class Migration(migrations.Migration):
    dependencies = [("app", "0009_credit_card_billing")]
    operations = [
        migrations.AddField(
            model_name="metafinanceira",
            name="conta",
            field=models.OneToOneField(
                null=True, on_delete=django.db.models.deletion.CASCADE,
                related_name="meta_financeira", to="app.poupanca",
            ),
        ),
        migrations.RunPython(link_existing_goals),
        migrations.AlterField(
            model_name="metafinanceira",
            name="conta",
            field=models.OneToOneField(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="meta_financeira", to="app.poupanca",
            ),
        ),
    ]
