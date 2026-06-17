from rest_framework.routers import DefaultRouter
from .views import FuncionarioViewSet

# O Router do DRF gera as URLs automaticamente a partir do ViewSet
router = DefaultRouter()

# Registra o ViewSet no router
# 'funcionarios' → será o prefixo da URL: /api/funcionarios/
router.register(r'funcionarios', FuncionarioViewSet)

# urlpatterns é o que o Django espera encontrar num arquivo de URLs
urlpatterns = router.urls