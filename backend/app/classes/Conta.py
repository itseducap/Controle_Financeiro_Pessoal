from decimal import Decimal
from django.db import models
from django.db.models import F

# Mantém a importação usada pelo exemplo existente em backend/tests/test.py.
from .Usuario import Usuario as Usuario
from .Pessoa import PessoaFisica


class MovimentoInvalido(Exception):
    pass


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
        null=True,
        blank=True,
    )
    ativa = models.BooleanField(default=True)
    padrao = models.BooleanField(default=False)

    def __str__(self) -> str:
        return self.nome

    @property
    def cartao_credito(self) -> "CartaoCredito | None":
        return getattr(self, "cartaocredito", None)

    def aplicar_movimento(self, variacao: Decimal) -> None:
        """Aplica um crédito (positivo) ou débito (negativo) na conta."""
        cartao = self.cartao_credito
        if cartao is not None:
            cartao.aplicar_movimento(variacao)
        elif not self.alterar_saldo(variacao):
            raise MovimentoInvalido("The account balance could not be updated.")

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
    valor_fatura = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))

    def save(self, *args, **kwargs):
        self.saldo = None
        self.padrao = False
        super().save(*args, **kwargs)

    @property
    def cartao_credito(self) -> "CartaoCredito":
        return self

    @property
    def limite_disponivel(self):
        if self.limite is None:
            return None
        return min(self.limite, max(Decimal("0"), self.limite - self.valor_fatura))

    def aplicar_movimento(self, variacao: Decimal) -> None:
        if self.atualizar_fatura(variacao):
            return
        if variacao < 0:
            raise MovimentoInvalido("The purchase exceeds the available credit limit.")
        raise MovimentoInvalido("The payment exceeds the outstanding credit card bill.")

    def atualizar_fatura(self, variacao: Decimal) -> bool:
        cartao = CartaoCredito.objects.filter(pk=self.pk)
        if variacao < 0:
            cartao = cartao.filter(limite__gte=F("valor_fatura") - variacao)
        else:
            cartao = cartao.filter(valor_fatura__gte=variacao)
        return bool(cartao.update(valor_fatura=F("valor_fatura") - variacao))


class Investimento(Conta):
    taxa_rendimento = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
    )

class Outro(Conta):
    pass
