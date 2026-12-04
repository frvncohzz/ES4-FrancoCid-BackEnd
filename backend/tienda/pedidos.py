from datetime import datetime, time, timedelta
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from rest_framework import mixins, serializers, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from .models import DetallePedido, Pedido, Producto


class LineaEntrada(serializers.Serializer):
    producto = serializers.IntegerField(min_value=1)
    cantidad = serializers.IntegerField(min_value=1, max_value=10)


class EntradaPedido(serializers.Serializer):
    productos = LineaEntrada(many=True, allow_empty=False)
    hora_retiro = serializers.TimeField()
    observacion = serializers.CharField(required=False, allow_blank=True)

    def validate_hora_retiro(self, hora):
        ahora = timezone.localtime()
        retiro = datetime.combine(ahora.date(), hora, tzinfo=ahora.tzinfo)
        if not time(8) <= hora <= time(18) or retiro < ahora + timedelta(minutes=20):
            raise ValidationError("Elige una hora de hoy entre 08:00 y 18:00, con 20 minutos de anticipación.")
        return hora

    def validate_productos(self, lineas):
        if sum(x["cantidad"] for x in lineas) > 10:
            raise ValidationError("El máximo es de 10 unidades por pedido.")
        if len({x["producto"] for x in lineas}) != len(lineas):
            raise ValidationError("Indica una sola cantidad por producto.")
        return lineas


class LineaSalida(serializers.ModelSerializer):
    nombre = serializers.CharField(source="producto.nombre")

    class Meta:
        model = DetallePedido
        fields = ["producto", "nombre", "cantidad", "precio_unitario", "subtotal"]


class SalidaPedido(serializers.ModelSerializer):
    detalles = LineaSalida(many=True)
    cliente_nombre = serializers.CharField(source="cliente.username")

    class Meta:
        model = Pedido
        fields = "__all__"


class Pedidos(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = SalidaPedido

    def get_queryset(self):
        pedidos = Pedido.objects.select_related("cliente").prefetch_related("detalles__producto").order_by("-fecha")
        if self.action in {"cancelar", "avanzar"}:
            pedidos = pedidos.select_for_update(of=("self",))
        if not self.request.user.is_staff:
            return pedidos.filter(cliente=self.request.user)
        pedidos = pedidos.filter(fecha__date=timezone.localdate())
        estado = self.request.query_params.get("estado")
        return pedidos.filter(estado=estado) if estado else pedidos

    @transaction.atomic
    def create(self, request):
        if request.user.is_staff:
            raise PermissionDenied("Solo un cliente puede crear pedidos.")
        entrada = EntradaPedido(data=request.data)
        entrada.is_valid(raise_exception=True)
        valores = dict(entrada.validated_data)
        lineas = valores.pop("productos")
        pedido = Pedido.objects.create(cliente=request.user, **valores)
        for linea in sorted(lineas, key=lambda item: item["producto"]):
            producto = Producto.objects.select_for_update().select_related("categoria").filter(pk=linea["producto"]).first()
            cantidad = linea["cantidad"]
            if not producto or not producto.disponible or not producto.categoria.activa:
                raise ValidationError({"productos": f"Producto no disponible (ID {linea['producto']})."})
            actualizado = Producto.objects.filter(pk=producto.pk, stock__gte=cantidad).update(stock=F("stock") - cantidad)
            if not actualizado:
                raise ValidationError({"productos": f"Stock insuficiente para {producto.nombre}."})
            subtotal = producto.precio * cantidad
            DetallePedido.objects.create(pedido=pedido, producto=producto, cantidad=cantidad,
                                        precio_unitario=producto.precio, subtotal=subtotal)
            pedido.total += subtotal
        pedido.save(update_fields=["total"])
        return Response(SalidaPedido(pedido).data, status=201)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def cancelar(self, request, pk=None):
        if request.user.is_staff:
            raise PermissionDenied("Solo el cliente puede cancelar su pedido.")
        pedido = self.get_object()
        if pedido.estado != Pedido.Estado.PENDIENTE:
            raise ValidationError({"estado": "Solo se puede cancelar un pedido pendiente."})
        for linea in pedido.detalles.order_by("producto_id"):
            Producto.objects.filter(pk=linea.producto_id).update(stock=F("stock") + linea.cantidad)
        pedido.estado = Pedido.Estado.CANCELADO
        pedido.save(update_fields=["estado"])
        return Response(SalidaPedido(pedido).data)


    @action(detail=True, methods=["post"])
    @transaction.atomic
    def avanzar(self, request, pk=None):
        if not request.user.is_staff:
            raise PermissionDenied("Solo el encargado puede avanzar un pedido.")
        pedido = self.get_object()
        siguientes = {Pedido.Estado.PENDIENTE: Pedido.Estado.PREPARACION,
                      Pedido.Estado.PREPARACION: Pedido.Estado.LISTO,
                      Pedido.Estado.LISTO: Pedido.Estado.ENTREGADO}
        siguiente = siguientes.get(pedido.estado)
        if not siguiente or request.data.get("estado", siguiente) != siguiente:
            raise ValidationError({"estado": "El pedido solo puede avanzar al estado siguiente."})
        pedido.estado = siguiente
        pedido.save(update_fields=["estado"])
        return Response(SalidaPedido(pedido).data)
