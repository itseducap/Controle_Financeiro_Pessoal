from decimal import Decimal
from django.db import models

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
    saldo = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    ativa = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.nome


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
