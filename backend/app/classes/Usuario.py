from django.core.exceptions import ValidationError
from django.db import models

from .Pessoa import PessoaFisica


class Usuario(PessoaFisica):
    login = models.CharField(max_length=150, unique=True, blank=True)
    senha_hash = models.CharField(max_length=255)
    data_criacao = models.DateTimeField(auto_now_add=True)

    @classmethod
    def adicionarConta(
        cls, *, nome, cpf, senha, login="", email="", telefone="", data_nascimento=None
    ):
        """Cria e salva um usuário com acesso ao Orbit."""
        email = email.strip()
        login = login.strip() or email
        if not login:
            raise ValidationError({"login": "Informe um login ou endereço de e-mail."})

        usuario = cls(
            nome=nome.strip(),
            cpf=cpf.strip(),
            login=login,
            email=email,
            telefone=telefone.strip(),
            data_nascimento=data_nascimento,
        )
        try:
            usuario.hash_senha = senha
        except ValueError as exc:
            raise ValidationError({"senha": str(exc)}) from exc
        usuario.full_clean()
        usuario.save()
        return usuario

    @property
    def hash_senha(self) -> str:
        return self.senha_hash

    @hash_senha.setter
    def hash_senha(self, senha: str) -> None:
        """Mantém o setter que recebe a senha em texto para código existente."""
        from ..helpers import hashing_senha

        self.senha_hash = hashing_senha(senha)

    def save(self, *args, **kwargs) -> None:
        # Mantém a regra: se não informar login, usa o email
        if not self.login and self.email:
            self.login = self.email
        super().save(*args, **kwargs)
