from django.db import models

from .Categoria import Categoria
from .Conta import Conta
from .Orcamento import Orcamento
from .Parcelamento import Parcelamento
from .Usuario import Usuario


class Transacao(models.Model):
    valor = models.DecimalField(max_digits=12, decimal_places=2)
    data = models.DateField()
    descricao = models.CharField(max_length=255)
    efetivada = models.BooleanField(default=False)

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.SET_NULL,
        related_name="transacoes",
        null=True,
        blank=True,
    )
    conta = models.ForeignKey(
        Conta,
        on_delete=models.CASCADE,
        related_name="transacoes",
        null=True,
        blank=True,
    )
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name="transacoes",
        null=True,
        blank=True,
    )
    orcamento = models.ForeignKey(
        Orcamento,
        on_delete=models.SET_NULL,
        related_name="transacoes",
        null=True,
        blank=True,
    )

    def __str__(self) -> str:
        return f"{self.descricao} - R$ {self.valor}"


class Receita(Transacao):
    fonte = models.CharField(max_length=100)
    recorrente = models.BooleanField(default=False)


class Despesa(Transacao):
    forma_pagamento = models.CharField(max_length=50)
    fixa = models.BooleanField(default=False)


class Transferencia(Transacao):
    conta_origem = models.ForeignKey(
        Conta,
        on_delete=models.PROTECT,
        related_name="transferencias_origem",
    )
    conta_destino = models.ForeignKey(
        Conta,
        on_delete=models.PROTECT,
        related_name="transferencias_destino",
    )
    parcelamento = models.ForeignKey(
        Parcelamento,
        on_delete=models.SET_NULL,
        related_name="transferencias",
        null=True,
        blank=True,
    )