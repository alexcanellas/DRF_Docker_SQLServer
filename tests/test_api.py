import pytest
from rest_framework.test import APIClient
from rest_framework import status
from funcionarios.models import Funcionario


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def funcionario_payload():
    return {
        "nome": "João Silva",
        "cargo": "Analista",
        "email": "joao.silva@empresa.com",
        "data_admissao": "2024-01-15",
        "ativo": True
    }


@pytest.fixture
def funcionario_criado(funcionario_payload):
    return Funcionario.objects.create(**funcionario_payload)


@pytest.mark.django_db
class TestFuncionarioAPI:

    def test_listar_funcionarios(self, client):
        response = client.get('/api/funcionarios/')
        assert response.status_code == status.HTTP_200_OK

    def test_criar_funcionario(self, client, funcionario_payload):
        response = client.post('/api/funcionarios/', funcionario_payload, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['nome'] == funcionario_payload['nome']
        assert response.data['email'] == funcionario_payload['email']

    def test_buscar_funcionario_por_id(self, client, funcionario_criado):
        print(f"\nBuscando funcionário ID: {funcionario_criado.id}")
        print(f"Nome esperado: {funcionario_criado.nome}")
        response = client.get(f'/api/funcionarios/{funcionario_criado.id}/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['nome'] == funcionario_criado.nome

    def test_atualizar_funcionario(self, client, funcionario_criado):
        payload = {"cargo": "Analista Sênior"}
        response = client.patch(f'/api/funcionarios/{funcionario_criado.id}/', payload, format='json')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['cargo'] == "Analista Sênior"

    def test_deletar_funcionario(self, client, funcionario_criado):
        response = client.delete(f'/api/funcionarios/{funcionario_criado.id}/')
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert Funcionario.objects.filter(id=funcionario_criado.id).count() == 0

    def test_criar_funcionario_email_duplicado(self, client, funcionario_payload, funcionario_criado):
        response = client.post('/api/funcionarios/', funcionario_payload, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_buscar_funcionario_inexistente(self, client):
        response = client.get('/api/funcionarios/9999/')
        assert response.status_code == status.HTTP_404_NOT_FOUND