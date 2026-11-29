from django.db import models


class Parcelamento(models.Model):
    num_parcelas = models.PositiveSmallIntegerField()
    valor_parcela = models.DecimalField(max_digits=12, decimal_places=2)
    parcela_atual = models.PositiveSmallIntegerField(default=1)

    def __str__(self) -> str:
        return f"Parcela {self.parcela_atual}/{self.num_parcelas} - R$ {self.valor_parcela}"