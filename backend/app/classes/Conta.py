from decimal import Decimal
from django.db import models
from django.db.models import F

# Mantém a importação usada pelo exemplo existente em backend/tests/test.py.
from .Usuario import Usuario as Usuario
from .Pessoa import PessoaFisica


class Conta(models.Model):
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name="contas",
        null=True,
        blank=True,
    )
    nome = models.CharField(max_length=100)
    descricao = models.CharField(max_length=200, blank=True, default="")
    saldo = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    ativa = models.BooleanField(default=True)
    padrao = models.BooleanField(default=False)

    def __str__(self) -> str:
        return self.nome

    def alterar_saldo(self, variacao: Decimal) -> bool:
        """Aplica um crédito ou débito sem sobrescrever alterações concorrentes."""
        limite = Decimal("9999999999.99")
        return bool(
            Conta.objects.filter(
                pk=self.pk,
                usuario_id=self.usuario_id,
                ativa=True,
                saldo__gte=-limite - min(variacao, Decimal("0")),
                saldo__lte=limite - max(variacao, Decimal("0")),
            ).update(saldo=F("saldo") + variacao)
        )


class Carteira(Conta):
    pass


class ContaCorrente(Conta):
    limite = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )


class Poupanca(Conta):
    taxa_rendimento = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
    )


class CartaoCredito(Conta):
    limite = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )
    dia_fechamento = models.PositiveSmallIntegerField(null=True, blank=True)
    dia_vencimento = models.PositiveSmallIntegerField(null=True, blank=True)


class Investimento(Conta):
    taxa_rendimento = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
    )

class Outro(Conta):
    pass
