import pytest
from django.core.exceptions import ValidationError
from funcionarios.models import Funcionario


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
class TestFuncionarioModel:

    def test_criar_funcionario(self, funcionario_payload):
        funcionario = Funcionario.objects.create(**funcionario_payload)
        assert funcionario.id is not None
        assert funcionario.nome == "João Silva"
        assert funcionario.cargo == "Analista"
        assert funcionario.email == "joao.silva@empresa.com"
        assert funcionario.ativo == True
        assert funcionario.criado_em is not None

    def test_str_representation(self, funcionario_payload):
        funcionario = Funcionario.objects.create(**funcionario_payload)
        assert str(funcionario) == "João Silva — Analista"

    def test_ativo_default_true(self, funcionario_payload):
        funcionario_payload.pop('ativo')
        funcionario = Funcionario.objects.create(**funcionario_payload)
        assert funcionario.ativo == True

    def test_email_unico(self, funcionario_payload):
        Funcionario.objects.create(**funcionario_payload)
        with pytest.raises(Exception):
            Funcionario.objects.create(**funcionario_payload)

    def test_ordenacao_por_nome(self, funcionario_payload):
        Funcionario.objects.create(**funcionario_payload)
        Funcionario.objects.create(
            nome="Ana Costa",
            cargo="Desenvolvedora",
            email="ana.costa@empresa.com",
            data_admissao="2024-02-01",
            ativo=True
        )
        funcionarios = Funcionario.objects.all()
        assert funcionarios[0].nome == "Ana Costa"
        assert funcionarios[1].nome == "João Silva"

    def test_nome_tabela(self):
        assert Funcionario._meta.db_table == 'funcionarios'
