from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(["GET"])
def me(request):
    usuario = request.user
    return Response({"id": usuario.pk, "username": usuario.username,
                     "rol": "encargado" if usuario.is_staff else "cliente"})
