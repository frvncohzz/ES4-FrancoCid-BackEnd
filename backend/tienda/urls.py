from rest_framework.routers import SimpleRouter
from .catalogo import Categorias, Productos
from .pedidos import Pedidos

router = SimpleRouter()
router.register("categorias", Categorias, basename="categoria")
router.register("productos", Productos, basename="producto")
router.register("pedidos", Pedidos, basename="pedido")
urlpatterns = router.urls
