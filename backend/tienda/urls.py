from rest_framework.routers import SimpleRouter
from .catalogo import Categorias, Productos

router = SimpleRouter()
router.register("categorias", Categorias, basename="categoria")
router.register("productos", Productos, basename="producto")
urlpatterns = router.urls
