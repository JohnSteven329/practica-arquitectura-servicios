import socket
import json

HOST = "127.0.0.1"
PORT = 65433


def enviar_correo_confirmacion(email, datos_pedido):
    print(f"[Notificaciones] Enviando correo a {email}...")
    print(f"[Notificaciones] Datos del pedido: {datos_pedido}")

    return {
        "status": "200 OK",
        "mensaje": f"Correo de confirmación enviado a {email}"
    }


servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
servidor.bind((HOST, PORT))
servidor.listen()

print(f"Microservicio de notificaciones escuchando en {HOST}:{PORT}...")

while True:
    conexion, direccion = servidor.accept()
    print(f"Cliente conectado al microservicio de notificaciones: {direccion}")

    datos = conexion.recv(4096).decode()

    if datos:
        peticion = json.loads(datos)

        email = peticion.get("email")
        datos_pedido = peticion.get("datos_pedido")

        respuesta = enviar_correo_confirmacion(email, datos_pedido)

        conexion.send(json.dumps(respuesta).encode())

    conexion.close()