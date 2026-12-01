from django.db.models import ProtectedError
from rest_framework import filters, permissions, serializers, viewsets
from rest_framework.response import Response
from .models import Categoria, Producto


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = "__all__"


class ProductoSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source="categoria.nombre", read_only=True)

    class Meta:
        model = Producto
        fields = "__all__"


class AccesoCatalogo(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.method in permissions.SAFE_METHODS or request.user.is_staff)


class CatalogoViewSet(viewsets.ModelViewSet):
    permission_classes = [AccesoCatalogo]

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response({"detail": self.mensaje_protegido}, status=409)


class Categorias(CatalogoViewSet):
    serializer_class = CategoriaSerializer
    mensaje_protegido = "La categoría tiene productos asociados."

    def get_queryset(self):
        categorias = Categoria.objects.order_by("nombre")
        return categorias if self.request.user.is_staff else categorias.filter(activa=True)


class Productos(CatalogoViewSet):
    serializer_class = ProductoSerializer
    mensaje_protegido = "El producto figura en un pedido."
    filter_backends = [filters.SearchFilter]
    search_fields = ["nombre", "codigo"]

    def get_queryset(self):
        productos = Producto.objects.select_related("categoria").order_by("nombre", "id")
        if not self.request.user.is_staff:
            productos = productos.filter(disponible=True, categoria__activa=True)
        params = self.request.query_params
        if "categoria" in params:
            categoria = serializers.IntegerField(min_value=1).run_validation(params["categoria"])
            productos = productos.filter(categoria_id=categoria)
        if "disponible" in params:
            disponible = serializers.BooleanField().run_validation(params["disponible"])
            productos = productos.filter(disponible=disponible)
        return productos
