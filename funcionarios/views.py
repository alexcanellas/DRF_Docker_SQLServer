from rest_framework import viewsets
from .models import Funcionario
from .serializers import FuncionarioSerializer


class FuncionarioViewSet(viewsets.ModelViewSet):

    # Define quais registros serão retornados pela API
    # Aqui retornamos todos os funcionários, já ordenados por nome (definido no Meta do modelo)
    queryset = Funcionario.objects.all()

    # Define qual serializer será usado para converter os dados
    serializer_class = FuncionarioSerializer
