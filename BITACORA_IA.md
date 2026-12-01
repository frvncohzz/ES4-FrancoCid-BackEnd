# Bitácora de desarrollo con IA

El usuario pidió implementar RF-01 a RF-06 de la Evaluación 4 y usar el diagrama de la Evaluación 3 para los modelos. Codex leyó el diagrama, construyó la API y el cliente React y verificó los recorridos locales. La carpeta ES3 correspondía a otro proyecto. Se creó un repositorio independiente, con commits etiquetados [IA].

## Revisiones realizadas por Codex

| Hallazgo | Corrección y comprobación |
|---|---|
| La primera prueba de JWT intentaba abrir una sesión Django al retirar la autenticación simulada. El proyecto usa JWT y la prueba falló. | Se usó un cliente HTTP limpio. La prueba verificó 401, el par de tokens, los 30 minutos y el perfil. |
| La vista de refresco estándar devolvía un error de campo si faltaba el token. La pauta pide 401 sin credencial válida. | Se añadió una respuesta 401 para ese caso y una aserción específica. |
| Vaciar temporalmente el campo numérico del carrito convertía la cadena vacía en cero y podía quitar la línea al editarla. | El formulario conserva el producto y explica cómo usar el botón Quitar. |

## Evidencia

Las pruebas de API cubren autorización, filtros, paginación, precios, códigos HTTP, horario, rollback, reposición, visibilidad entre clientes y avance secuencial. En navegador se recorrieron el inicio de sesión, una ruta restringida, el carrito, el historial, la gestión de productos y pedidos y la recuperación tras caducar el acceso. Las pruebas de navegador emplearon una base independiente y un horario controlado para el retiro.

Este registro describe el trabajo de Codex. El estudiante puede añadir aquí su propia revisión y los cambios que decida hacer.
