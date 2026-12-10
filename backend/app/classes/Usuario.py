from django.db import models

from .Pessoa import PessoaFisica


class Usuario(PessoaFisica):
    login = models.CharField(max_length=150, unique=True, blank=True)
    senha_hash = models.CharField(max_length=255)
    data_criacao = models.DateTimeField(auto_now_add=True)

    @property
    def hash_senha(self) -> str:
        return self.senha_hash

    @hash_senha.setter
    def hash_senha(self, senha: str) -> None:
        """Mantém o setter que recebe a senha em texto para código existente."""
        if len(senha) <= 3:
            raise ValueError("A senha deve ter mais de 3 caracteres.")

        from ..helpers import hashing_senha

        self.senha_hash = hashing_senha(senha)

    def save(self, *args, **kwargs) -> None:
        # Mantém a regra: se não informar login, usa o email
        if not self.login and self.email:
            self.login = self.email
        super().save(*args, **kwargs)