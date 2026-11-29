from abc import ABC, abstractmethod

# Mantém a importação usada pelo exemplo existente em backend/tests/test.py.
from .Usuario import Usuario as Usuario


class Conta(ABC):
    @abstractmethod
    def __init__(
        self,
        *,
        id: int,
        nome: str,
        saldo: float = 0.0,
        ativa: bool = True,
    ) -> None:
        self.id = id
        self.nome = nome
        self.saldo = saldo
        self.ativa = ativa

    @property
    def id(self) -> int:
        return self._id

    @id.setter
    def id(self, id: int) -> None:
        self._id = id

    @property
    def nome(self) -> str:
        return self._nome

    @nome.setter
    def nome(self, nome: str) -> None:
        self._nome = nome

    @property
    def saldo(self) -> float:
        return self._saldo

    @saldo.setter
    def saldo(self, saldo: float) -> None:
        self._saldo = saldo

    @property
    def ativa(self) -> bool:
        return self._ativa

    @ativa.setter
    def ativa(self, ativa: bool) -> None:
        self._ativa = ativa


class Carteira(Conta):
    def __init__(
        self, *, id: int, nome: str, saldo: float = 0.0, ativa: bool = True
    ) -> None:
        super().__init__(id=id, nome=nome, saldo=saldo, ativa=ativa)


class ContaCorrente(Conta):
    def __init__(
        self,
        *,
        id: int,
        nome: str,
        saldo: float = 0.0,
        ativa: bool = True,
        limite: float | None = None,
    ) -> None:
        super().__init__(id=id, nome=nome, saldo=saldo, ativa=ativa)
        self.limite = limite

    @property
    def limite(self) -> float | None:
        """Limite do cheque especial, quando disponível."""
        return self._limite

    @limite.setter
    def limite(self, limite: float | None) -> None:
        self._limite = limite


class Poupanca(Conta):
    def __init__(
        self,
        *,
        id: int,
        nome: str,
        saldo: float = 0.0,
        ativa: bool = True,
        taxa_rendimento: float | None = None,
    ) -> None:
        super().__init__(id=id, nome=nome, saldo=saldo, ativa=ativa)
        self.taxa_rendimento = taxa_rendimento

    @property
    def taxa_rendimento(self) -> float | None:
        return self._taxa_rendimento

    @taxa_rendimento.setter
    def taxa_rendimento(self, taxa_rendimento: float | None) -> None:
        self._taxa_rendimento = taxa_rendimento


class CartaoCredito(Conta):
    def __init__(
        self,
        *,
        id: int,
        nome: str,
        saldo: float = 0.0,
        ativa: bool = True,
        limite: float | None = None,
        dia_fechamento: int | None = None,
        dia_vencimento: int | None = None,
    ) -> None:
        super().__init__(id=id, nome=nome, saldo=saldo, ativa=ativa)
        self.limite = limite
        self.dia_fechamento = dia_fechamento
        self.dia_vencimento = dia_vencimento

    @property
    def limite(self) -> float | None:
        """Limite de crédito do cartão, quando informado."""
        return self._limite

    @limite.setter
    def limite(self, limite: float | None) -> None:
        self._limite = limite

    @property
    def dia_fechamento(self) -> int | None:
        return self._dia_fechamento

    @dia_fechamento.setter
    def dia_fechamento(self, dia_fechamento: int | None) -> None:
        self._dia_fechamento = dia_fechamento

    @property
    def dia_vencimento(self) -> int | None:
        return self._dia_vencimento

    @dia_vencimento.setter
    def dia_vencimento(self, dia_vencimento: int | None) -> None:
        self._dia_vencimento = dia_vencimento


class Investimento(Conta):
    def __init__(
        self,
        *,
        id: int,
        nome: str,
        saldo: float = 0.0,
        ativa: bool = True,
        taxa_rendimento: float | None = None,
    ) -> None:
        super().__init__(id=id, nome=nome, saldo=saldo, ativa=ativa)
        self.taxa_rendimento = taxa_rendimento

    @property
    def taxa_rendimento(self) -> float | None:
        return self._taxa_rendimento

    @taxa_rendimento.setter
    def taxa_rendimento(self, taxa_rendimento: float | None) -> None:
        self._taxa_rendimento = taxa_rendimento


class Outro(Conta):
    def __init__(
        self, *, id: int, nome: str, saldo: float = 0.0, ativa: bool = True
    ) -> None:
        super().__init__(id=id, nome=nome, saldo=saldo, ativa=ativa)
