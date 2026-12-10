from decimal import Decimal
from django.db import models

from .Usuario import Usuario

class MetaFinanceira(models.Model):
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name="metas",
        null=True,
        blank=True,
    )
    nome = models.CharField(max_length=120)
    valor_alvo = models.DecimalField(max_digits=12, decimal_places=2)
    valor_atual = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    data_limite = models.DateField()

    def __str__(self) -> str:
        return self.nome