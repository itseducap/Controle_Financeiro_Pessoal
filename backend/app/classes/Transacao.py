from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .Categoria import Categoria
    from .Conta import Conta
    from .Parcelamento import Parcelamento
    from .Usuario import Usuario


class Transacao(ABC):
    @abstractmethod
    def __init__(
        self,
        *,
        id: int,
        valor: float,
        data: date,
        descricao: str,
        efetivada: bool = False,
        categoria: Categoria | None = None,
        conta: Conta | None = None,
        usuario: Usuario | None = None,
    ) -> None:
        self.id = id
        self.valor = valor
        self.data = data
        self.descricao = descricao
        self.efetivada = efetivada
        self.categoria = categoria
        self.conta = conta
        self.usuario = usuario

    @property
    def id(self) -> int:
        return self._id

    @id.setter
    def id(self, id: int) -> None:
        self._id = id

    @property
    def valor(self) -> float:
        return self._valor

    @valor.setter
    def valor(self, valor: float) -> None:
        self._valor = valor

    @property
    def data(self) -> date:
        return self._data

    @data.setter
    def data(self, data: date) -> None:
        self._data = data

    @property
    def descricao(self) -> str:
        return self._descricao

    @descricao.setter
    def descricao(self, descricao: str) -> None:
        self._descricao = descricao

    @property
    def efetivada(self) -> bool:
        return self._efetivada

    @efetivada.setter
    def efetivada(self, efetivada: bool) -> None:
        self._efetivada = efetivada

    @property
    def categoria(self) -> Categoria | None:
        return self._categoria

    @categoria.setter
    def categoria(self, categoria: Categoria | None) -> None:
        self._categoria = categoria

    @property
    def conta(self) -> Conta | None:
        return self._conta

    @conta.setter
    def conta(self, conta: Conta | None) -> None:
        self._conta = conta

    @property
    def usuario(self) -> Usuario | None:
        return self._usuario

    @usuario.setter
    def usuario(self, usuario: Usuario | None) -> None:
        self._usuario = usuario


class Receita(Transacao):
    def __init__(
        self,
        *,
        id: int,
        valor: float,
        data: date,
        descricao: str,
        fonte: str,
        recorrente: bool = False,
        efetivada: bool = False,
        categoria: Categoria | None = None,
        conta: Conta | None = None,
        usuario: Usuario | None = None,
    ) -> None:
        super().__init__(
            id=id,
            valor=valor,
            data=data,
            descricao=descricao,
            efetivada=efetivada,
            categoria=categoria,
            conta=conta,
            usuario=usuario,
        )
        self.fonte = fonte
        self.recorrente = recorrente

    @property
    def fonte(self) -> str:
        return self._fonte

    @fonte.setter
    def fonte(self, fonte: str) -> None:
        self._fonte = fonte

    @property
    def recorrente(self) -> bool:
        return self._recorrente

    @recorrente.setter
    def recorrente(self, recorrente: bool) -> None:
        self._recorrente = recorrente


class Despesa(Transacao):
    def __init__(
        self,
        *,
        id: int,
        valor: float,
        data: date,
        descricao: str,
        forma_pagamento: str,
        fixa: bool = False,
        efetivada: bool = False,
        categoria: Categoria | None = None,
        conta: Conta | None = None,
        usuario: Usuario | None = None,
    ) -> None:
        super().__init__(
            id=id,
            valor=valor,
            data=data,
            descricao=descricao,
            efetivada=efetivada,
            categoria=categoria,
            conta=conta,
            usuario=usuario,
        )
        self.forma_pagamento = forma_pagamento
        self.fixa = fixa

    @property
    def forma_pagamento(self) -> str:
        return self._forma_pagamento

    @forma_pagamento.setter
    def forma_pagamento(self, forma_pagamento: str) -> None:
        self._forma_pagamento = forma_pagamento

    @property
    def fixa(self) -> bool:
        return self._fixa

    @fixa.setter
    def fixa(self, fixa: bool) -> None:
        self._fixa = fixa


class Transferencia(Transacao):
    def __init__(
        self,
        *,
        id: int,
        valor: float,
        data: date,
        descricao: str,
        conta_origem: Conta,
        conta_destino: Conta,
        efetivada: bool = False,
        usuario: Usuario | None = None,
        parcelamento: Parcelamento | None = None,
    ) -> None:
        super().__init__(
            id=id,
            valor=valor,
            data=data,
            descricao=descricao,
            efetivada=efetivada,
            usuario=usuario,
        )
        self.conta_origem = conta_origem
        self.conta_destino = conta_destino
        self.parcelamento = parcelamento

    @property
    def conta_origem(self) -> Conta:
        return self._conta_origem

    @conta_origem.setter
    def conta_origem(self, conta_origem: Conta) -> None:
        self._conta_origem = conta_origem

    @property
    def conta_destino(self) -> Conta:
        return self._conta_destino

    @conta_destino.setter
    def conta_destino(self, conta_destino: Conta) -> None:
        self._conta_destino = conta_destino

    @property
    def parcelamento(self) -> Parcelamento | None:
        return self._parcelamento

    @parcelamento.setter
    def parcelamento(self, parcelamento: Parcelamento | None) -> None:
        self._parcelamento = parcelamento
