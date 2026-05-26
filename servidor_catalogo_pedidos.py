import socket
import json
import uuid

HOST = "127.0.0.1"
PORT = 65432


class ServicioRestEbooks:
    def __init__(self):
        self._recursos = {
            "/libros/1": {"titulo": "Sistemas Distribuidos 101", "precio": 25.0},
            "/libros/2": {"titulo": "El mito del mes hombre", "precio": 30.0},
            "/pedidos": {}
        }

    def peticion_http(self, metodo, url, parametros=None):
        metodo = metodo.upper()

        if parametros is None:
            parametros = {}

        if metodo == "GET":
            return self._recursos.get(url, {"error": "404 Not Found"})

        elif metodo == "POST":
            if url == "/pedidos":
                id_pedido = str(uuid.uuid4())[:8]
                nueva_url = f"/pedidos/{id_pedido}"

                self._recursos[nueva_url] = {
                    "libro_id": parametros.get("libro_id"),
                    "cantidad": parametros.get("cantidad"),
                    "estado": "creado"
                }

                return {
                    "status": "201 Created",
                    "url_recurso": nueva_url
                }

        elif metodo == "PUT":
            if url in self._recursos:
                self._recursos[url].update(parametros)

                return {
                    "status": "200 OK",
                    "recurso": self._recursos[url]
                }

        elif metodo == "DELETE":
            if url in self._recursos:
                del self._recursos[url]

                return {
                    "status": "200 OK",
                    "mensaje": "Recurso eliminado"
                }

        return {"error": "405 Method Not Allowed o Recurso Inválido"}


servicio = ServicioRestEbooks()

servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
servidor.bind((HOST, PORT))
servidor.listen()

print(f"Servidor de catálogo y pedidos escuchando en {HOST}:{PORT}...")

while True:
    conexion, direccion = servidor.accept()
    print(f"Cliente conectado: {direccion}")

    datos = conexion.recv(4096).decode()

    if datos:
        peticion = json.loads(datos)

        metodo = peticion.get("metodo")
        url = peticion.get("url")
        parametros = peticion.get("parametros")

        respuesta = servicio.peticion_http(metodo, url, parametros)

        conexion.send(json.dumps(respuesta).encode())

    conexion.close()