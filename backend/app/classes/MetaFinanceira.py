from decimal import Decimal
from django.db import models, transaction
from django.db.models import F

from .Conta import Poupanca
from .Usuario import Usuario

class MetaFinanceira(models.Model):
    conta = models.OneToOneField(Poupanca, on_delete=models.CASCADE, related_name="meta_financeira")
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

    @classmethod
    @transaction.atomic
    def criar_com_poupanca(cls, *, usuario, nome, valor_alvo, data_limite):
        conta = Poupanca.objects.create(usuario=usuario, nome=nome[:100])
        return cls.objects.create(
            usuario=usuario, conta=conta, nome=nome,
            valor_alvo=valor_alvo, data_limite=data_limite,
        )

    def atualizar_valor_atual(self, variacao: Decimal) -> bool:
        limite = Decimal("9999999999.99")
        return bool(
            MetaFinanceira.objects.filter(
                pk=self.pk,
                usuario_id=self.usuario_id,
                valor_atual__gte=-limite - min(variacao, Decimal("0")),
                valor_atual__lte=limite - max(variacao, Decimal("0")),
            ).update(valor_atual=F("valor_atual") + variacao)
        )
