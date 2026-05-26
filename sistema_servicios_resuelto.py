import uuid

# =====================================================================
# SIMULACIÓN DE MICROSERVICIOS (BACKEND)
# =====================================================================

class ServicioEbooks:
    """Simula un microservicio con una Interfaz Específica (Estilo Objeto Remoto)."""
    def __init__(self):
        # Base de datos simulada en el servidor (Objeto con estado)
        self._inventario = {
            "1": {"titulo": "Sistemas Distribuidos 101", "precio": 25.0},
            "2": {"titulo": "El mito del mes hombre", "precio": 30.0}
        }
        self._pedidos = {}

    # EJERCICIO 1:
    # El método fue renombrado de obtener_detalles_libro a consultar_item_catalogo.
    # Si el cliente sigue llamando obtener_detalles_libro, se produce AttributeError.
    def consultar_item_catalogo(self, libro_id):
        return self._inventario.get(libro_id, None)

    def registrar_orden_compra(self, libro_id, cantidad):
        if libro_id in self._inventario:
            id_pedido = str(uuid.uuid4())[:8]
            total = self._inventario[libro_id]["precio"] * cantidad
            self._pedidos[id_pedido] = {
                "libro_id": libro_id,
                "cantidad": cantidad,
                "total": total
            }
            return {"id_pedido": id_pedido, "total": total, "estado": "creado"}
        return {"error": "Libro no encontrado"}


class ServicioRestEbooks:
    """Simula un microservicio accesible mediante una Interfaz Uniforme (Estilo REST)."""
    def __init__(self):
        self._recursos = {
            "/libros/1": {"titulo": "Sistemas Distribuidos 101", "precio": 25.0},
            "/libros/2": {"titulo": "El mito del mes hombre", "precio": 30.0},
            "/pedidos": {}
        }

    # --- INTERFAZ UNIFORME (Solo 4 operaciones fijas) ---
    def peticion_http(self, metodo, url, parametros=None):
        metodo = metodo.upper()
        parametros = parametros or {}

        if metodo == "GET":
            # Obtener el estado de un recurso
            return self._recursos.get(url, {"error": "404 Not Found"})

        elif metodo == "POST":
            # Crear un nuevo recurso
            if url == "/pedidos":
                id_pedido = str(uuid.uuid4())[:8]
                nueva_url = f"/pedidos/{id_pedido}"
                self._recursos[nueva_url] = {
                    "libro_id": parametros.get("libro_id"),
                    "cantidad": parametros.get("cantidad"),
                    "estado": "creado"
                }
                return {"status": "201 Created", "url_recurso": nueva_url}

        elif metodo == "PUT":
            # Modificar un recurso existente (Transferir nuevo estado)
            if url in self._recursos:
                self._recursos[url].update(parametros)
                return {"status": "200 OK", "recurso": self._recursos[url]}

        elif metodo == "DELETE":
            # Eliminar un recurso
            if url in self._recursos:
                del self._recursos[url]
                return {"status": "200 OK", "mensaje": "Recurso eliminado"}

        return {"error": "405 Method Not Allowed o Recurso Inválido"}


class MicroservicioNotificaciones:
    """Simula un microservicio independiente para enviar confirmaciones por correo."""

    def enviar_correo_confirmacion(self, email, datos_pedido):
        print(f"[Notificaciones] Enviando correo a {email}...")
        print(f"[Notificaciones] Datos del pedido: {datos_pedido}")
        return {
            "status": "200 OK",
            "mensaje": f"Correo de confirmación enviado a {email}"
        }


# =====================================================================
# APLICACIÓN CLIENTE (FRONTEND SIMULADO)
# =====================================================================

if __name__ == "__main__":
    print("--- EJERCICIO 1: QUIEBRE DE INTERFAZ ESPECÍFICA ---")
    srv_especifico = ServicioEbooks()

    # El cliente antiguo sigue esperando el método obtener_detalles_libro.
    # Como el backend lo renombró, esta llamada falla.
    try:
        libro = srv_especifico.obtener_detalles_libro("1")
        print(f"[Cliente] Datos del libro expuesto: {libro}")
    except AttributeError as error:
        print("[Cliente] Error por acoplamiento fuerte:", error)

    # Cliente actualizado para continuar con la demostración.
    libro_actualizado = srv_especifico.consultar_item_catalogo("1")
    print(f"[Cliente actualizado] Datos del libro: {libro_actualizado}")

    pedido = srv_especifico.registrar_orden_compra(libro_id="1", cantidad=2)
    print(f"[Cliente actualizado] Resultado del pedido específico: {pedido}\n")

    print("--- EJERCICIO 2 Y 3: INTERFAZ REST + NOTIFICACIONES ---")
    srv_rest = ServicioRestEbooks()
    srv_notificaciones = MicroservicioNotificaciones()

    # GET: consultar libro existente.
    libro_rest = srv_rest.peticion_http("GET", "/libros/1")
    print(f"[Cliente REST] Recurso obtenido: {libro_rest}")

    # POST: crear pedido.
    nuevo_pedido = srv_rest.peticion_http("POST", "/pedidos", {"libro_id": "1", "cantidad": 2})
    print(f"[Cliente REST] Resultado POST: {nuevo_pedido}")

    # PUT: cambiar estado del pedido de creado a pagado usando la URL devuelta por el POST.
    url_pedido = nuevo_pedido.get("url_recurso")
    pedido_pagado = srv_rest.peticion_http("PUT", url_pedido, {"estado": "pagado"})
    print(f"[Cliente REST] Resultado PUT: {pedido_pagado}")

    # Si el pedido fue pagado correctamente, se invoca el microservicio de notificaciones.
    if pedido_pagado.get("status") == "200 OK":
        respuesta_correo = srv_notificaciones.enviar_correo_confirmacion(
            "cliente@correo.com",
            pedido_pagado.get("recurso")
        )
        print(f"[Cliente] Resultado notificación: {respuesta_correo}")

    # DELETE: eliminar libro /libros/2.
    respuesta_delete = srv_rest.peticion_http("DELETE", "/libros/2")
    print(f"[Cliente REST] Resultado DELETE /libros/2: {respuesta_delete}")

    # GET posterior al DELETE para comprobar el 404.
    verificacion_borrado = srv_rest.peticion_http("GET", "/libros/2")
    print(f"[Cliente REST] GET /libros/2 después del DELETE: {verificacion_borrado}\n")

    print("--- EJERCICIO 4: ERROR REST EN TIEMPO DE EJECUCIÓN ---")
    libro_inexistente = srv_rest.peticion_http("GET", "/libros/999")
    print(f"[Cliente REST] GET /libros/999: {libro_inexistente}")
