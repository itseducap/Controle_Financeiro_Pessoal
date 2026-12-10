from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.utils import timezone

from .Categoria import Categoria
from .Conta import Conta
from .MetaFinanceira import MetaFinanceira
from .Orcamento import Orcamento
from .Parcelamento import Parcelamento
from .Usuario import Usuario

EXPENSE_CATEGORIES = ("Housing", "Food & groceries", "Lifestyle")
INCOME_CATEGORY = "Income"


class TransacaoInvalida(Exception):
    def __init__(self, message, *, fields=None, code="validation_error", status=400):
        super().__init__(message)
        self.fields = fields
        self.code = code
        self.status = status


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
    meta = models.ForeignKey(
        MetaFinanceira,
        on_delete=models.SET_NULL,
        related_name="transacoes",
        null=True,
        blank=True,
    )

    def __str__(self) -> str:
        return f"{self.descricao} - R$ {self.valor}"

    @transaction.atomic
    def registrar_solicitacao(self, usuario, dados):
        if not self._state.adding or self.pk is not None:
            raise TransacaoInvalida("This transaction has already been posted.", status=409)

        centavos = dados.get("amount")
        if type(centavos) is not int or not 1 <= centavos <= 100_000_000:
            raise TransacaoInvalida(
                "Enter a valid amount.",
                fields={"amount": "Enter an amount between R$ 0.01 and R$ 1,000,000."},
            )

        contas = Conta.objects.select_for_update().filter(usuario=usuario, ativa=True)
        self.usuario = usuario
        self.valor = Decimal(centavos).scaleb(-2)
        alteracoes = self.preparar_contas(contas, dados)
        self.preparar_meta(dados.get("goalId"))
        self._persistir(dados, alteracoes)
        return self

    def preparar_contas(self, contas, dados):
        if "accountId" in dados:
            conta_id = self._ler_id(dados["accountId"])
            self.conta = contas.filter(pk=conta_id).first()
            if self.conta is None:
                raise TransacaoInvalida(
                    "Check the submitted values.",
                    fields={"accountId": "Choose one of your active accounts."},
                )
        else:
            self.conta = contas.filter(cartaocredito__isnull=True).order_by("-padrao", "pk").first()
        if self.conta is None:
            raise TransacaoInvalida(
                "Create an account before adding transactions.",
                code="default_account_missing",
                status=409,
            )
        variacao = self.variacao_saldo()
        if variacao > 0 and hasattr(self.conta, "cartaocredito"):
            raise TransacaoInvalida(
                "Credit cards can only receive bill payments.",
                fields={"accountId": "Choose a cash account for income, or use Pay credit card bill."},
            )
        return {self.conta: variacao}

    def variacao_saldo(self):
        raise NotImplementedError

    def preparar_meta(self, valor):
        if valor is not None:
            raise TransacaoInvalida(
                "Check the submitted values.",
                fields={"goalId": "Savings goals can only be funded with a transfer to their savings account."},
            )
        self.meta = None

    @staticmethod
    def _ler_id(valor):
        if isinstance(valor, str) and valor.isascii() and valor.isdecimal() and len(valor) <= 19:
            valor = int(valor)
        if type(valor) is int and 0 < valor <= 2**63 - 1:
            return valor
        return None

    def preparar_categoria(self, dados):
        raise NotImplementedError

    @staticmethod
    def ler_data(valor):
        hoje = timezone.localdate()
        if valor is None:
            return hoje
        if isinstance(valor, str):
            try:
                dia = date.fromisoformat(valor)
            except ValueError:
                pass
            else:
                if dia.isoformat() == valor and dia <= hoje:
                    return dia
        raise TransacaoInvalida(
            "Check the submitted values.",
            fields={"date": "Enter a valid transaction date on or before today."},
        )

    def _persistir(self, dados, alteracoes):
        descricao = dados.get("name")
        if not isinstance(descricao, str) or not 1 <= len(descricao.strip()) <= 255:
            raise TransacaoInvalida(
                "Check the submitted values.",
                fields={"name": "Enter a transaction description."},
            )
        self.descricao = descricao.strip()
        self.data = self.ler_data(dados.get("date"))
        self.preparar_categoria(dados)
        self.efetivada = True
        try:
            self.full_clean(exclude=["transacao_ptr"])
        except ValidationError as exc:
            raise TransacaoInvalida("Check the submitted values.") from exc
        self.save()
        for conta, variacao in alteracoes.items():
            cartao = getattr(conta, "cartaocredito", None)
            if cartao is not None:
                if not cartao.atualizar_fatura(variacao):
                    mensagem = (
                        "The purchase exceeds the available credit limit."
                        if variacao < 0 else "The payment exceeds the outstanding credit card bill."
                    )
                    raise TransacaoInvalida(mensagem, status=409)
            elif not conta.alterar_saldo(variacao):
                raise TransacaoInvalida("The account balance could not be updated.", status=409)
        if self.meta is not None and not self.meta.atualizar_valor_atual(self.valor):
            raise TransacaoInvalida("The savings goal could not be updated.", status=409)


class Receita(Transacao):
    fonte = models.CharField(max_length=100)
    recorrente = models.BooleanField(default=False)

    def variacao_saldo(self):
        return self.valor

    def preparar_categoria(self, dados):
        self.fonte = self.descricao[:100]
        self.categoria = Categoria.resolver(INCOME_CATEGORY, "income")


class Despesa(Transacao):
    forma_pagamento = models.CharField(max_length=50)
    fixa = models.BooleanField(default=False)

    def variacao_saldo(self):
        return -self.valor

    def preparar_categoria(self, dados):
        categoria = dados.get("category")
        if categoria not in EXPENSE_CATEGORIES:
            raise TransacaoInvalida(
                "Check the submitted values.",
                fields={"category": "Choose a supported expense category."},
            )
        self.forma_pagamento = "Other"
        self.categoria = Categoria.resolver(categoria, "expense")


class Transferencia(Transacao):
    pagamento_fatura = models.BooleanField(default=False)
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

    def preparar_contas(self, contas, dados):
        origem = self._ler_id(dados.get("sourceAccountId"))
        destino = self._ler_id(dados.get("destinationAccountId"))
        if origem is None or destino is None or origem == destino:
            raise TransacaoInvalida("Choose two different accounts for the transfer.")

        encontradas = {conta.pk: conta for conta in contas.filter(pk__in=(origem, destino)).order_by("pk")}
        if origem not in encontradas or destino not in encontradas:
            raise TransacaoInvalida("Both transfer accounts must be active and belong to you.", status=409)
        self.conta_origem = encontradas[origem]
        self.conta_destino = encontradas[destino]
        if hasattr(self.conta_origem, "cartaocredito"):
            raise TransacaoInvalida("Choose a cash account as the source.")
        destino_cartao = hasattr(self.conta_destino, "cartaocredito")
        if self.pagamento_fatura and not destino_cartao:
            raise TransacaoInvalida("Choose a credit card to pay.")
        if not self.pagamento_fatura and destino_cartao:
            raise TransacaoInvalida("Credit cards can only receive bill payments.")
        self.conta = self.conta_origem
        return {self.conta_origem: -self.valor, self.conta_destino: self.valor}

    def preparar_categoria(self, dados):
        self.categoria = None

    def preparar_meta(self, valor):
        if valor is None or self.pagamento_fatura:
            super().preparar_meta(valor)
            return
        meta_id = self._ler_id(valor)
        self.meta = MetaFinanceira.objects.select_for_update().filter(
            pk=meta_id, usuario=self.usuario, conta_id=self.conta_destino_id,
        ).first()
        if self.meta is None:
            raise TransacaoInvalida(
                "Check the submitted values.",
                fields={"goalId": "Choose the goal linked to the destination savings account."},
            )
