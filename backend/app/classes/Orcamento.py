from django.db import models

from .Categoria import Categoria
from .Usuario import Usuario


class Orcamento(models.Model):
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name="orcamentos",
        null=True,
        blank=True,
    )
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.SET_NULL,
        related_name="orcamentos",
        null=True,
        blank=True,
    )
    mes = models.PositiveSmallIntegerField()
    ano = models.PositiveSmallIntegerField()
    valor_limite = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self) -> str:
        return f"Orçamento {self.mes:02d}/{self.ano}"