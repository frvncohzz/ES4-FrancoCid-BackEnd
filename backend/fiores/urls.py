from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView
from tienda.sesion import me, RenovarToken

urlpatterns = [
    path("api/auth/login/", TokenObtainPairView.as_view()),
    path("api/auth/refresh/", RenovarToken.as_view()),
    path("api/me/", me),
    path("api/", include("tienda.urls")),
]
