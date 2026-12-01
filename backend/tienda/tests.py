from datetime import datetime, timedelta
from io import StringIO
from unittest.mock import patch
from zoneinfo import ZoneInfo
from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework.test import APITestCase, APIClient
from rest_framework_simplejwt.tokens import AccessToken
from .models import Categoria, Producto, Pedido


class FlujosAPI(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("datos_demo", stdout=StringIO())
        cls.cliente = get_user_model().objects.get(username="cliente1")
        cls.otro = get_user_model().objects.get(username="cliente2")
        cls.staff = get_user_model().objects.get(username="encargado")
        cls.item = Producto.objects.get(codigo="CAF-001")
        cls.ruta = "/api/pedidos/"

    def setUp(self):
        self.client.force_authenticate(self.cliente)
        reloj = patch("django.utils.timezone.now", return_value=datetime(2026, 6, 1, 10, tzinfo=ZoneInfo("America/Santiago")))
        reloj.start()
        self.addCleanup(reloj.stop)

    def pedir(self, cantidad=2, hora="10:20", extras=None):
        return self.client.post(self.ruta, {"hora_retiro":hora, "productos":[
            {"producto":self.item.id, "cantidad":cantidad}, *(extras or [])]}, format="json")

    def test_jwt(self):
        self.client = APIClient()
        for ruta in ["me/", "productos/", "categorias/", "pedidos/"]:
            self.assertEqual(self.client.get("/api/" + ruta).status_code, 401)
        self.cliente.set_password("solo-prueba-local")
        self.cliente.save()
        self.assertEqual(self.client.post("/api/auth/refresh/", {}).status_code, 401)
        par = self.client.post("/api/auth/login/", {"username":self.cliente.username,"password":"solo-prueba-local"}).data
        token = AccessToken(par["access"])
        self.assertEqual(token["exp"] - token["iat"], 1800)
        self.assertEqual(self.client.post("/api/auth/refresh/", {"refresh":par["refresh"]}).status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + par["access"])
        self.assertEqual(self.client.get("/api/me/").data["rol"], "cliente")

    def test_catalogo_y_paginacion(self):
        pagina = self.client.get("/api/productos/").data
        self.assertEqual(len(pagina["results"]), 10)
        self.assertEqual(pagina["count"], 19)
        self.assertEqual(self.client.get("/api/productos/?search=CAF-001").data["count"], 1)
        self.assertEqual(self.client.get("/api/productos/?disponible=false").data["count"], 0)
        self.assertEqual(self.client.post("/api/categorias/", {"nombre":"Nueva"}).status_code, 403)
        self.client.force_authenticate(self.staff)
        self.assertEqual(self.client.get("/api/productos/?disponible=false").data["count"], 1)
        self.assertEqual(self.client.get(f"/api/productos/?categoria={self.item.categoria_id}").data["count"], 5)
        self.assertEqual(self.client.delete(f"/api/categorias/{self.item.categoria_id}/").status_code,409)

    def test_validaciones_y_crud(self):
        self.client.force_authenticate(self.staff)
        datos = {"categoria":self.item.categoria_id,"nombre":"Prueba","codigo":"BAD","precio":99,"stock":-1}
        resp = self.client.post("/api/productos/", datos)
        self.assertEqual(resp.status_code,400)
        self.assertTrue({"codigo","precio","stock"} <= resp.data.keys())
        datos.update(codigo="CAF-999",precio=20000,stock=1)
        nuevo = self.client.post("/api/productos/", datos)
        self.assertEqual(nuevo.status_code,201)
        url = f"/api/productos/{nuevo.data['id']}/"
        self.assertEqual(self.client.patch(url, {"precio":20001}).status_code,400)
        self.assertEqual(self.client.patch(url, {"precio":100}).status_code,200)
        self.assertEqual(self.client.delete(url).status_code,204)
        self.assertEqual(self.client.get(url).status_code,404)

    def test_horario_y_limites(self):
        for hora in ["07:59","10:19","18:01"]:
            self.assertEqual(self.pedir(hora=hora).status_code,400)
        self.assertEqual(self.pedir(cantidad=11).status_code,400)
        self.assertEqual(self.pedir(extras=[{"producto":self.item.id,"cantidad":1}]).status_code,400)
        self.assertEqual(self.pedir(cantidad=10,hora="18:00").status_code,201)

    def test_todo_o_nada(self):
        agotado = Producto.objects.get(stock=0)
        resp = self.pedir(extras=[{"producto":agotado.pk,"cantidad":1}])
        self.assertEqual(resp.status_code,400)
        self.assertIn(agotado.nombre, str(resp.data))
        self.assertFalse(Pedido.objects.exists())
        self.item.refresh_from_db()
        self.assertEqual(self.item.stock,12)

    def test_historial_precio_y_cancelacion(self):
        pedido = self.pedir().data
        self.assertEqual(pedido["total"],2*self.item.precio)
        self.assertEqual(pedido["detalles"][0]["precio_unitario"],self.item.precio)
        url = f"{self.ruta}{pedido['id']}/"
        self.client.force_authenticate(self.otro)
        self.assertEqual(self.client.get(self.ruta).data["count"],0)
        self.assertEqual(self.client.get(url).status_code,404)
        self.assertEqual(self.client.post(url+"cancelar/").status_code,404)
        self.client.force_authenticate(self.cliente)
        self.assertEqual(self.client.post(url+"avanzar/").status_code,403)
        self.assertEqual(self.client.post(url+"cancelar/").status_code,200)
        self.assertEqual(self.client.post(url+"cancelar/").status_code,400)
        self.item.refresh_from_db()
        self.assertEqual(self.item.stock,12)

    def test_gestion_del_dia(self):
        pedido = self.pedir().data
        url = f"{self.ruta}{pedido['id']}/avanzar/"
        self.client.force_authenticate(self.staff)
        self.assertEqual(self.client.delete(f"/api/productos/{self.item.pk}/").status_code,409)
        self.assertEqual(self.client.post(url,{"estado":"Listo"}).status_code,400)
        for estado in ["En preparación","Listo","Entregado"]:
            self.assertEqual(self.client.post(url).data["estado"],estado)
        self.assertEqual(self.client.post(url).status_code,400)
        self.assertEqual(self.client.get(self.ruta+"?estado=Pendiente").data["count"],0)
        Pedido.objects.update(fecha=datetime(2026,5,31,10,tzinfo=ZoneInfo("America/Santiago")))
        self.assertEqual(self.client.get(self.ruta).data["count"],0)
