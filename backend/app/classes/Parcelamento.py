class Parcelamento:
    def __init__(
        self,
        *,
        id: int,
        num_parcelas: int,
        valor_parcela: float,
        parcela_atual: int,
    ) -> None:
        self.id = id
        self.num_parcelas = num_parcelas
        self.valor_parcela = valor_parcela
        self.parcela_atual = parcela_atual

    @property
    def id(self) -> int:
        return self._id

    @id.setter
    def id(self, id: int) -> None:
        self._id = id

    @property
    def num_parcelas(self) -> int:
        return self._num_parcelas

    @num_parcelas.setter
    def num_parcelas(self, num_parcelas: int) -> None:
        self._num_parcelas = num_parcelas

    @property
    def valor_parcela(self) -> float:
        return self._valor_parcela

    @valor_parcela.setter
    def valor_parcela(self, valor_parcela: float) -> None:
        self._valor_parcela = valor_parcela

    @property
    def parcela_atual(self) -> int:
        return self._parcela_atual

    @parcela_atual.setter
    def parcela_atual(self, parcela_atual: int) -> None:
        self._parcela_atual = parcela_atual
