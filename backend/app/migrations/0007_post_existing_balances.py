from collections import defaultdict
from decimal import Decimal

from django.db import migrations
from django.db.models import F


def post_existing_balances(apps, schema_editor):
    Account = apps.get_model("app", "Conta")
    alias = schema_editor.connection.alias
    changes = defaultdict(Decimal)

    # The old dashboard included these entries in the displayed balance
    # regardless of efetivada. Preserve that balance after reads switch to saldo.
    for model_name, sign in (("Receita", 1), ("Despesa", -1)):
        model = apps.get_model("app", model_name)
        entries = model.objects.using(alias).filter(
            usuario__isnull=False, conta__usuario_id=F("usuario_id")
        )
        for account_id, amount in entries.values_list("conta_id", "valor").iterator():
            changes[account_id] += sign * amount
        entries.update(efetivada=True)

    limit = Decimal("9999999999.99")
    for account in Account.objects.using(alias).filter(pk__in=changes).iterator():
        balance = account.saldo + changes[account.pk]
        if abs(balance) > limit:
            raise ValueError(f"Account {account.pk} balance exceeds the saldo field limit.")
        Account.objects.using(alias).filter(pk=account.pk).update(saldo=balance)


class Migration(migrations.Migration):
    dependencies = [("app", "0006_account_dashboard_fields")]
    operations = [migrations.RunPython(post_existing_balances)]
