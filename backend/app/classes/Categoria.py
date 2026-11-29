class Categoria:
    def __init__(self, *, id: int, nome: str, tipo: str) -> None:
        self.id = id
        self.nome = nome
        self.tipo = tipo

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
    def tipo(self) -> str:
        return self._tipo

    @tipo.setter
    def tipo(self, tipo: str) -> None:
        self._tipo = tipo
