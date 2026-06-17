import pytest
from funcionarios.models import Funcionario
from funcionarios.serializers import FuncionarioSerializer


@pytest.fixture
def funcionario_payload():
    return {
        "nome": "João Silva",
        "cargo": "Analista",
        "email": "joao.silva@empresa.com",
        "data_admissao": "2024-01-15",
        "ativo": True
    }


@pytest.mark.django_db
class TestFuncionarioSerializer:

    def test_serializer_campos_corretos(self, funcionario_payload):
        funcionario = Funcionario.objects.create(**funcionario_payload)
        serializer = FuncionarioSerializer(funcionario)
        campos = serializer.data.keys()
        assert 'id' in campos
        assert 'nome' in campos
        assert 'cargo' in campos
        assert 'email' in campos
        assert 'data_admissao' in campos
        assert 'ativo' in campos
        assert 'criado_em' in campos

    def test_serializer_dados_corretos(self, funcionario_payload):
        funcionario = Funcionario.objects.create(**funcionario_payload)
        serializer = FuncionarioSerializer(funcionario)
        assert serializer.data['nome'] == "João Silva"
        assert serializer.data['cargo'] == "Analista"
        assert serializer.data['email'] == "joao.silva@empresa.com"
        assert serializer.data['ativo'] == True

    def test_serializer_valida_dados_validos(self, funcionario_payload):
        serializer = FuncionarioSerializer(data=funcionario_payload)
        assert serializer.is_valid() == True

    def test_serializer_rejeita_email_invalido(self, funcionario_payload):
        funcionario_payload['email'] = 'isso-nao-e-um-email'
        serializer = FuncionarioSerializer(data=funcionario_payload)
        assert serializer.is_valid() == False
        assert 'email' in serializer.errors

    def test_serializer_rejeita_campos_obrigatorios_faltando(self):
        serializer = FuncionarioSerializer(data={"nome": "João"})
        assert serializer.is_valid() == False
        assert 'email' in serializer.errors
        assert 'cargo' in serializer.errors
        assert 'data_admissao' in serializer.errors

    def test_serializer_campos_read_only(self, funcionario_payload):
        funcionario_payload['id'] = 999
        funcionario_payload['criado_em'] = '2020-01-01T00:00:00Z'
        serializer = FuncionarioSerializer(data=funcionario_payload)
        assert serializer.is_valid() == True
        # id e criado_em não devem aparecer nos dados validados
        assert 'id' not in serializer.validated_data
        assert 'criado_em' not in serializer.validated_data

    def test_serializer_rejeita_email_duplicado(self, funcionario_payload):
        Funcionario.objects.create(**funcionario_payload)
        serializer = FuncionarioSerializer(data=funcionario_payload)
        assert serializer.is_valid() == False
        assert 'email' in serializer.errors