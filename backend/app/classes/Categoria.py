from django.db import models

class Categoria(models.Model):
    nome = models.CharField(max_length=100)
    tipo = models.CharField(max_length=50)

    @classmethod
    def resolver(cls, nome, tipo):
        categoria = cls.objects.filter(nome=nome).order_by("pk").first()
        return categoria if categoria is not None else cls.objects.create(nome=nome, tipo=tipo)
