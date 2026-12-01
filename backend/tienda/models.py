from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models


class Categoria(models.Model):
    nombre = models.CharField(max_length=50, unique=True)
    descripcion = models.TextField(blank=True)
    activa = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT)
    codigo = models.CharField(max_length=10, unique=True, validators=[
        RegexValidator(r"\ACAF-[0-9]{3}\Z", "Usa el formato CAF-000.")])
    nombre = models.CharField(max_length=100)
    precio = models.IntegerField(validators=[MinValueValidator(100), MaxValueValidator(20000)])
    stock = models.PositiveIntegerField()
    disponible = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre


class Pedido(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = "Pendiente"
        PREPARACION = "En preparación"
        LISTO = "Listo"
        ENTREGADO = "Entregado"
        CANCELADO = "Cancelado"

    cliente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    fecha = models.DateTimeField(auto_now_add=True)
    hora_retiro = models.TimeField()
    estado = models.CharField(max_length=15, choices=Estado.choices, default=Estado.PENDIENTE)
    total = models.PositiveIntegerField(default=0)
    observacion = models.TextField(blank=True)


class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, related_name="detalles", on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    precio_unitario = models.PositiveIntegerField()
    subtotal = models.PositiveIntegerField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["pedido", "producto"], name="linea_unica")]
