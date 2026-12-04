from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenRefreshView


class RenovarToken(TokenRefreshView):
    def post(self, request, *args, **kwargs):
        if not request.data.get("refresh"):
            return Response({"detail": "Falta el token de refresco."}, status=401,
                            headers={"WWW-Authenticate": "Bearer"})
        return super().post(request, *args, **kwargs)


@api_view(["GET"])
def me(request):
    usuario = request.user

    grupos = usuario.groups
    rol = "cliente"
    if usuario.is_staff:
        rol = "encargado"
    elif grupos.filter(name="barista").exists():
        rol = "barista"

    return Response({"id": usuario.pk, "username": usuario.username,
                     "rol": rol})
