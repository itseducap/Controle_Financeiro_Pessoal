from abc import ABC, abstractmethod
from datetime import date


class Pessoa(ABC):
    @abstractmethod
    def __init__(
        self,
        nome: str,
        *,
        id: int | None = None,
        email: str = "",
        telefone: str = "",
    ) -> None:
        self.id = id
        self.nome = nome
        self.email = email
        self.telefone = telefone

    @property
    def id(self) -> int | None:
        return self._id

    @id.setter
    def id(self, id: int | None) -> None:
        self._id = id

    @property
    def nome(self) -> str:
        return self._nome

    @nome.setter
    def nome(self, nome: str) -> None:
        self._nome = nome

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, email: str) -> None:
        self._email = email

    @property
    def telefone(self) -> str:
        return self._telefone

    @telefone.setter
    def telefone(self, telefone: str) -> None:
        self._telefone = telefone


class PessoaFisica(Pessoa):
    def __init__(
        self,
        *,
        nome: str,
        cpf: str,
        data_nascimento: date | None = None,
        id: int | None = None,
        email: str = "",
        telefone: str = "",
    ) -> None:
        super().__init__(nome, id=id, email=email, telefone=telefone)
        self.cpf = cpf
        self.data_nascimento = data_nascimento

    @property
    def cpf(self) -> str:
        return self._cpf

    @cpf.setter
    def cpf(self, cpf: str) -> None:
        self._cpf = cpf

    @property
    def data_nascimento(self) -> date | None:
        return self._data_nascimento

    @data_nascimento.setter
    def data_nascimento(self, data_nascimento: date | None) -> None:
        self._data_nascimento = data_nascimento


class PessoaJuridica(Pessoa):
    def __init__(
        self,
        *,
        nome: str,
        cnpj: str,
        razao_social: str = "",
        id: int | None = None,
        email: str = "",
        telefone: str = "",
    ) -> None:
        super().__init__(nome, id=id, email=email, telefone=telefone)
        self.cnpj = cnpj
        self.razao_social = razao_social

    @property
    def cnpj(self) -> str:
        return self._cnpj

    @cnpj.setter
    def cnpj(self, cnpj: str) -> None:
        self._cnpj = cnpj

    @property
    def razao_social(self) -> str:
        return self._razao_social

    @razao_social.setter
    def razao_social(self, razao_social: str) -> None:
        self._razao_social = razao_social


Pessoa_Fisica = PessoaFisica
Pessoa_Juridica = PessoaJuridica
