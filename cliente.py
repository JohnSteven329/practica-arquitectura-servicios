import socket
import json


def enviar_peticion(host, port, peticion):
    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    cliente.connect((host, port))

    cliente.send(json.dumps(peticion).encode())

    respuesta = cliente.recv(4096).decode()

    cliente.close()

    return json.loads(respuesta)


HOST = "127.0.0.1"

PUERTO_CATALOGO_PEDIDOS = 65432
PUERTO_NOTIFICACIONES = 65433


print("--- CLIENTE: DEMOSTRACIÓN REST CON SERVIDOR REAL ---")

# GET: consultar libro 1
respuesta_get = enviar_peticion(HOST, PUERTO_CATALOGO_PEDIDOS, {
    "metodo": "GET",
    "url": "/libros/1"
})

print(f"[Cliente] GET /libros/1: {respuesta_get}")


# POST: crear pedido
nuevo_pedido = enviar_peticion(HOST, PUERTO_CATALOGO_PEDIDOS, {
    "metodo": "POST",
    "url": "/pedidos",
    "parametros": {
        "libro_id": "1",
        "cantidad": 2
    }
})

print(f"[Cliente] POST /pedidos: {nuevo_pedido}")


# PUT: cambiar estado del pedido a pagado
url_pedido = nuevo_pedido["url_recurso"]

pedido_pagado = enviar_peticion(HOST, PUERTO_CATALOGO_PEDIDOS, {
    "metodo": "PUT",
    "url": url_pedido,
    "parametros": {
        "estado": "pagado"
    }
})

print(f"[Cliente] PUT {url_pedido}: {pedido_pagado}")


# Llamar al microservicio de notificaciones
respuesta_notificacion = enviar_peticion(HOST, PUERTO_NOTIFICACIONES, {
    "email": "cliente@correo.com",
    "datos_pedido": pedido_pagado["recurso"]
})

print(f"[Cliente] Notificación: {respuesta_notificacion}")


# DELETE: eliminar libro 2
respuesta_delete = enviar_peticion(HOST, PUERTO_CATALOGO_PEDIDOS, {
    "metodo": "DELETE",
    "url": "/libros/2"
})

print(f"[Cliente] DELETE /libros/2: {respuesta_delete}")


# GET: comprobar que libro 2 fue eliminado
verificacion = enviar_peticion(HOST, PUERTO_CATALOGO_PEDIDOS, {
    "metodo": "GET",
    "url": "/libros/2"
})

print(f"[Cliente] GET /libros/2 después del DELETE: {verificacion}")


# Ejercicio 4: pedir libro inexistente
libro_inexistente = enviar_peticion(HOST, PUERTO_CATALOGO_PEDIDOS, {
    "metodo": "GET",
    "url": "/libros/999"
})

print(f"[Cliente] GET /libros/999: {libro_inexistente}")