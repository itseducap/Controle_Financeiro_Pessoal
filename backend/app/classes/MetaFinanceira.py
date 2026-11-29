from datetime import date


class MetaFinanceira:
    def __init__(
        self,
        *,
        id: int,
        nome: str,
        valor_alvo: float,
        data_limite: date,
        valor_atual: float = 0.0,
    ) -> None:
        self.id = id
        self.nome = nome
        self.valor_alvo = valor_alvo
        self.valor_atual = valor_atual
        self.data_limite = data_limite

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
    def valor_alvo(self) -> float:
        return self._valor_alvo

    @valor_alvo.setter
    def valor_alvo(self, valor_alvo: float) -> None:
        self._valor_alvo = valor_alvo

    @property
    def valor_atual(self) -> float:
        return self._valor_atual

    @valor_atual.setter
    def valor_atual(self, valor_atual: float) -> None:
        self._valor_atual = valor_atual

    @property
    def data_limite(self) -> date:
        return self._data_limite

    @data_limite.setter
    def data_limite(self, data_limite: date) -> None:
        self._data_limite = data_limite
