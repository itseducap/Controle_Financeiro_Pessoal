from django.db import migrations, models


def mark_existing_defaults(apps, schema_editor):
    Account = apps.get_model("app", "Conta")
    owners = Account.objects.exclude(usuario=None).values_list("usuario_id", flat=True).distinct()
    for owner_id in owners:
        account = Account.objects.filter(usuario_id=owner_id).order_by("pk").first()
        if account:
            Account.objects.filter(pk=account.pk).update(padrao=True)


class Migration(migrations.Migration):
    dependencies = [("app", "0005_transacao_parcelamento_despesa_receita_transferencia")]

    operations = [
        migrations.AddField(
            model_name="conta",
            name="descricao",
            field=models.CharField(blank=True, default="", max_length=200),
        ),
        migrations.AddField(
            model_name="conta",
            name="padrao",
            field=models.BooleanField(default=False),
        ),
        migrations.RunPython(mark_existing_defaults, migrations.RunPython.noop),
    ]
