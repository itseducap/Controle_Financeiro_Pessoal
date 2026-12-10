from django.db import models


class Pessoa(models.Model):
    nome = models.CharField(max_length=150)
    email = models.EmailField(blank=True, default="")
    telefone = models.CharField(max_length=20, blank=True, default="")

    class Meta:
        abstract = True

    def __str__(self) -> str:
        return self.nome


class PessoaFisica(Pessoa):
    cpf = models.CharField(max_length=14, unique=True)
    data_nascimento = models.DateField(null=True, blank=True)


class PessoaJuridica(Pessoa):
    cnpj = models.CharField(max_length=18, unique=True)
    razao_social = models.CharField(max_length=200, blank=True, default="")


Pessoa_Fisica = PessoaFisica
Pessoa_Juridica = PessoaJuridica
