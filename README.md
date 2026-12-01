# Cafetería Fiores

Aplicación local de pedidos para retiro. Implementa RF-01 a RF-06 de la Evaluación 4 con Django REST Framework, SimpleJWT, SQLite y React con Vite. El modelo proviene del diagrama de la Evaluación 3.

## Ejecutar en Windows

Abre PowerShell en la carpeta que contiene este README. Necesitas Node.js 22.12 o superior y Python 3.12. En este equipo puedes utilizar el Python incluido con Codex. En la primera terminal ejecuta:

```powershell
if (Get-Command py -ErrorAction SilentlyContinue) {
    py -3.12 -m venv .venv
} else {
    & "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m venv .venv
}
.\.venv\Scripts\python -m pip install -r backend/requirements.txt
.\.venv\Scripts\python backend/configurar.py
.\.venv\Scripts\python backend/manage.py migrate
.\.venv\Scripts\python backend/manage.py datos_demo
.\.venv\Scripts\python backend/manage.py runserver 127.0.0.1:8000
```

Guarda las claves que imprime `datos_demo` en la primera carga. Genera una para cada cuenta: `cliente1`, `cliente2` y `encargado`. Repetir el comando conserva los usuarios y pedidos. Para cambiar la clave de una cuenta de prueba, usa `.\.venv\Scripts\python backend/manage.py changepassword cliente1`.

Desde la raíz del mismo proyecto, en una segunda terminal:

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev -- --port 5173 --strictPort
```

Abre [Cafetería Fiores en localhost](http://localhost:5173). Las dos terminales deben seguir abiertas mientras usas la aplicación.

## Configuración

`backend/configurar.py` crea `backend/.env` a partir de la plantilla y genera una clave aleatoria. La base SQLite, el archivo de entorno y las dependencias están excluidos del repositorio.

| Variable | Uso |
|---|---|
| SECRET_KEY | Firma de Django y de los JWT |
| DEBUG | Activa la depuración con true |
| ALLOWED_HOSTS | Hosts aceptados, separados por comas |
| CORS_ALLOWED_ORIGINS | Orígenes autorizados para React, separados por comas |
| SQLITE_PATH | Archivo SQLite, relativo a backend o absoluto |
| VITE_API_URL | Opcional en el entorno de Vite. URL de la API terminada en /api/ |

## API

Todas las rutas comienzan con `/api/`. Envía el token en `Authorization: Bearer <access>`. Las listas devuelven diez elementos por página y aceptan `page`.

| Ruta | Métodos | Función |
|---|---|---|
| auth/login/ | POST | Recibe username y password, devuelve access y refresh |
| auth/refresh/ | POST | Recibe refresh y renueva el acceso de 30 minutos |
| me/ | GET | Usuario y rol |
| categorias/ · categorias/{id}/ | GET, POST en colección · GET, PUT, PATCH, DELETE en detalle | Catálogo de categorías |
| productos/ · productos/{id}/ | GET, POST en colección · GET, PUT, PATCH, DELETE en detalle | Catálogo de productos. Filtros search, categoria y disponible |
| pedidos/ | GET, POST | Historial propio o pedidos del día para el encargado. El encargado puede filtrar por estado. Solo el cliente crea pedidos |
| pedidos/{id}/ | GET | Detalle, cantidades, precios y total |
| pedidos/{id}/cancelar/ | POST | Cancela un pedido propio pendiente y repone el stock |
| pedidos/{id}/avanzar/ | POST | Avanza un paso. Puede enviarse el campo estado con el siguiente estado esperado |

Ejemplo de cuerpo para confirmar un pedido:

```json
{"hora_retiro":"12:30","observacion":"Para llevar","productos":[{"producto":1,"cantidad":2}]}
```

El retiro corresponde al mismo día en America/Santiago. El servidor comprueba la anticipación y toma los precios y el stock de la base en una sola transacción. Un pedido de otro cliente devuelve 404. Una escritura del catálogo por un cliente devuelve 403. Una eliminación protegida devuelve 409.

## Verificación

Desde la raíz, ejecuta `.\.venv\Scripts\python backend/manage.py test tienda`. Para compilar React ejecuta `npm.cmd run build --prefix frontend`.

Para reproducir el recorrido manual, entra como cliente, agrega un producto disponible y confirma con una hora válida. Revisa el detalle en **Mis pedidos**. Cancela uno pendiente y comprueba el stock. Con la cuenta de encargado abre **Pedidos del día** para avanzar un segundo pedido, o **Productos** para editar el catálogo. La carga de muestra incluye 4 categorías, 20 productos, uno agotado y otro oculto para clientes.
