from django.db import models


class Funcionario(models.Model):
    
    # Campo de texto com limite de 100 caracteres — nome completo do funcionário
    nome = models.CharField(max_length=100)
    
    # Campo de texto com limite de 100 caracteres — cargo do funcionário
    cargo = models.CharField(max_length=100)
    
    # Campo de email — o Django já valida o formato automaticamente
    email = models.EmailField(unique=True)
    
    # Campo de data — data de admissão na empresa
    data_admissao = models.DateField()
    
    # Campo booleano — indica se o funcionário está ativo
    # default=True significa que todo funcionário começa ativo
    ativo = models.BooleanField(default=True)
    
    # Campo criado automaticamente pelo Django
    # auto_now_add=True significa que é preenchido uma vez — na criação do registro
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Nome da tabela no banco de dados
        db_table = 'funcionarios'
        # Ordenação padrão — sempre que buscar funcionários, vem ordenado por nome
        ordering = ['nome']

    def __str__(self):
        # Define o que aparece quando o objeto é convertido em string
        # Ex: no admin, nos logs, no shell
        return f'{self.nome} — {self.cargo}'
# Create your models here.
