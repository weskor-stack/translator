import socket
import re
import json
from pathlib import Path


## Crear servidor TCP
def crear_servidor():

    ruta = Path(__file__).with_name("config.json")

    with open(ruta, encoding="utf-8") as archivo:
        config = json.load(archivo)

    ip = config["receiver"]["ip"]
    puerto = config["receiver"]["port"]

    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    servidor.bind((ip, puerto))
    servidor.listen()
    servidor.settimeout(1)

    return servidor


## Recibir cadenas completas
def recibir_datos(cliente):

    buffer = b""

    while True:

        try:
            datos = cliente.recv(4096)

        except socket.timeout:
            continue

        if not datos:
            break

        buffer += datos

        while True:

            final = re.search(rb"\r|,1/", buffer)

            if not final:
                break

            cadena = buffer[:final.end()]
            buffer = buffer[final.end():]

            yield cadena.decode("utf-8")


## Enviar respuesta al cliente
def enviar_respuesta(cliente, respuesta):

    cliente.sendall(respuesta.encode("utf-8"))


## Pruebas
if __name__ == "__main__":

    servidor = crear_servidor()

    ip, puerto = servidor.getsockname()

    print(f"Servidor escuchando en {ip}:{puerto}")

    try:

        print("\nEsperando conexión...")

        while True:

            try:
                cliente, direccion = servidor.accept()

            except socket.timeout:
                continue

            try:

                cliente.settimeout(1)

                print(f"Cliente conectado: {direccion}")

                for cadena in recibir_datos(cliente):

                    print(f"\nCadena recibida: {repr(cadena)}")

                    enviar_respuesta(cliente, "PASSED")

                    print("Respuesta enviada: PASSED")

            except OSError as e:
                print(f"Error de comunicación: {e}")

            finally:
                cliente.close()
                print("Cliente desconectado")

            print("\nEsperando conexión...")

    except KeyboardInterrupt:
        print("\nServidor detenido manualmente")

    finally:
        servidor.close()
        print("Servidor cerrado")