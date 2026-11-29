from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .Categoria import Categoria
    from .Transacao import Transacao


class Orcamento:
    def __init__(
        self,
        *,
        id: int,
        mes: int,
        ano: int,
        valor_limite: float,
        categoria: Categoria | None = None,
        transacoes: list[Transacao] | None = None,
    ) -> None:
        self.id = id
        self.mes = mes
        self.ano = ano
        self.valor_limite = valor_limite
        self.categoria = categoria
        self.transacoes = [] if transacoes is None else transacoes

    @property
    def id(self) -> int:
        return self._id

    @id.setter
    def id(self, id: int) -> None:
        self._id = id

    @property
    def mes(self) -> int:
        return self._mes

    @mes.setter
    def mes(self, mes: int) -> None:
        self._mes = mes

    @property
    def ano(self) -> int:
        return self._ano

    @ano.setter
    def ano(self, ano: int) -> None:
        self._ano = ano

    @property
    def valor_limite(self) -> float:
        return self._valor_limite

    @valor_limite.setter
    def valor_limite(self, valor_limite: float) -> None:
        self._valor_limite = valor_limite

    @property
    def categoria(self) -> Categoria | None:
        return self._categoria

    @categoria.setter
    def categoria(self, categoria: Categoria | None) -> None:
        self._categoria = categoria

    @property
    def transacoes(self) -> list[Transacao]:
        return self._transacoes

    @transacoes.setter
    def transacoes(self, transacoes: list[Transacao]) -> None:
        self._transacoes = transacoes
