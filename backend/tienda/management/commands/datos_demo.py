from secrets import token_urlsafe
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from tienda.models import Categoria, Producto

MENU = {
    "Café": ["Espresso", "Americano", "Cortado", "Latte", "Moca"],
    "Panadería": ["Marraqueta", "Croissant", "Pan de nuez", "Brioche", "Pan integral"],
    "Repostería": ["Brownie", "Kuchen de manzana", "Galleta de avena", "Alfajor", "Queque de limón"],
    "Bebidas": ["Jugo de naranja", "Limonada", "Agua mineral", "Té helado", "Chocolate frío"],
}


class Command(BaseCommand):
    help = "Carga el menú y muestra una clave aleatoria por cada usuario nuevo."

    @transaction.atomic
    def handle(self, *args, **options):
        for grupo, (nombre, productos) in enumerate(MENU.items()):
            categoria, _ = Categoria.objects.get_or_create(nombre=nombre)
            for pos, nombre_producto in enumerate(productos):
                indice = grupo * 5 + pos + 1
                Producto.objects.get_or_create(codigo=f"CAF-{indice:03}", defaults={
                    "nombre": nombre_producto, "categoria": categoria, "precio": 900 + 150 * indice,
                    "stock": 0 if indice == 5 else 12, "disponible": indice != 20,
                })
        for nombre in ["encargado", "cliente1", "cliente2"]:
            usuario, creado = get_user_model().objects.get_or_create(username=nombre)
            if creado:
                clave = token_urlsafe(12)
                usuario.set_password(clave)
                usuario.is_staff = nombre == "encargado"
                usuario.save()
                self.stdout.write(f"{nombre}  {clave}")
