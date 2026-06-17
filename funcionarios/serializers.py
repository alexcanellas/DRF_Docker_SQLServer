from rest_framework import serializers
from .models import Funcionario


class FuncionarioSerializer(serializers.ModelSerializer ):

    class Meta:
        # Diz ao serializer qual modelo ele representa
        model = Funcionario
        
        # '__all__' significa que todos os campos do modelo serão incluídos
        # Poderíamos listar manualmente: fields = ['id', 'nome', 'cargo', ...]
        fields = '__all__'
        # exclude = ['senha', 'token_recuperacao'] # Exemplo de como excluir campos específicos
        
        # Campos que a API vai retornar mas NÃO vai aceitar na entrada
        # O usuário não deve informar esses — o Django preenche automaticamente
        read_only_fields = ['id', 'criado_em']

        # extra_kwargs = {
        # # Garante que a senha só seja enviada (write_only) e adiciona um tamanho mínimo
        # 'password': {'write_only': True, 'min_length': 8},
        # # Torna o email obrigatório na validação do Serializer, mesmo se no Model ele não for
        # 'email': {'required': True}
    