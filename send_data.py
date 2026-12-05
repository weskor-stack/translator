import socket
import json
from pathlib import Path
from translator import traducir_cadena

## Establecer conexión con el servidor
def conectar_servidor():
    ruta = Path(__file__).with_name("config.json")

    with open(ruta, encoding="utf-8") as archivo:
        config = json.load(archivo)

    ip = config["server"]["ip"]
    puerto = config["server"]["port"]
    timeout = config["server"]["timeout"]

    cliente = socket.create_connection(
        (ip, puerto), timeout=timeout
    )

    return cliente

## Enviar cadena y recibir respuesta
def enviar_datos(cliente, cadena):

    cliente.sendall(cadena.encode("utf-8"))
    respuesta = cliente.recv(4096).decode("utf-8")

    if not respuesta:
        raise ConnectionError("El servidor cerró la conexión.")

    return respuesta


## Pruebas
# if __name__ == "__main__":

#     cliente = None

#     cadena_plc = (
#         "cmtrq,1,3,P,12345678,"
#         "Torque11_01:0.90&Nm%PASS;"
#         "Torque11_02:0.93&Nm%PASS;"
#         "Torque11_03:0.23&Nm%PASS,OK,1\r"
#     )

#     print("Cadena original:")
#     print(repr(cadena_plc))

#     cadenas = traducir_cadena(cadena_plc)

#     try:

#         cliente = conectar_servidor()

#         print("\nConexión establecida")

#         for cadena in cadenas:

#             print(f"\nCadena enviada: {cadena}")

#             respuesta = enviar_datos(cliente, cadena)

#             print(f"Respuesta recibida: {respuesta}")

#             if respuesta.strip() != "PASSED":
#                 print("Operación fallida. Se detiene la secuencia.")
#                 break

#     except socket.timeout:
#         print("Error: tiempo de espera agotado.")

#     except OSError as e:
#         print(f"Error de comunicación: {e}")

#     finally:

#         if cliente is not None:
#             cliente.close()
#             print("\nConexión cerrada")