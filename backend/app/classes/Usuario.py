from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING

from .Pessoa import PessoaFisica

if TYPE_CHECKING:
    from .Conta import Conta
    from .MetaFinanceira import MetaFinanceira
    from .Orcamento import Orcamento


class Usuario(PessoaFisica):
    def __init__(
        self,
        *,
        nome: str,
        cpf: str,
        login: str | None = None,
        senha_hash: str | None = None,
        id: int | None = None,
        email: str = "",
        telefone: str = "",
        data_nascimento: date | None = None,
        contas: list[Conta] | None = None,
        metas: list[MetaFinanceira] | None = None,
        orcamentos: list[Orcamento] | None = None,
        senha: str | None = None,
    ) -> None:
        super().__init__(
            nome=nome,
            cpf=cpf,
            data_nascimento=data_nascimento,
            id=id,
            email=email,
            telefone=telefone,
        )
        self.login = email if login is None else login
        self.data_criacao = datetime.now()
        if senha_hash is not None:
            self.senha_hash = senha_hash
        elif senha is not None:
            self.hash_senha = senha
        else:
            raise TypeError("Informe senha_hash ou senha.")
        self.contas = [] if contas is None else contas
        self.metas = [] if metas is None else metas
        self.orcamentos = [] if orcamentos is None else orcamentos

    @property
    def login(self) -> str:
        return self._login

    @login.setter
    def login(self, login: str) -> None:
        self._login = login

    @property
    def senha_hash(self) -> str:
        return self._senha_hash

    @senha_hash.setter
    def senha_hash(self, senha_hash: str) -> None:
        self._senha_hash = senha_hash

    @property
    def data_criacao(self) -> datetime:
        return self._data_criacao

    @data_criacao.setter
    def data_criacao(self, data_criacao: datetime) -> None:
        self._data_criacao = data_criacao

    @property
    def hash_senha(self) -> str:
        return self.senha_hash

    @hash_senha.setter
    def hash_senha(self, senha: str) -> None:
        """Mantém o setter que recebe a senha em texto para código existente."""
        if len(senha) <= 10:
            raise ValueError("A senha deve ter mais de 10 caracteres.")

        from ..helpers import hashing_senha

        self.senha_hash = hashing_senha(senha)

    @property
    def contas(self) -> list[Conta]:
        return self._contas

    @contas.setter
    def contas(self, contas: list[Conta]) -> None:
        self._contas = contas

    @property
    def metas(self) -> list[MetaFinanceira]:
        return self._metas

    @metas.setter
    def metas(self, metas: list[MetaFinanceira]) -> None:
        self._metas = metas

    @property
    def orcamentos(self) -> list[Orcamento]:
        return self._orcamentos

    @orcamentos.setter
    def orcamentos(self, orcamentos: list[Orcamento]) -> None:
        self._orcamentos = orcamentos
