import socket
from receive_data import (crear_servidor,recibir_datos,enviar_respuesta)
from translator import traducir_cadena
from send_data import (conectar_servidor,enviar_datos)

## Procesar cadena recibida del PLC
def procesar_cadena(plc, traceability, cadena_plc):
    cadenas = traducir_cadena(cadena_plc)

    for cadena in cadenas:
        ##print(f"Cadena traducida: {cadena}")

        respuesta = enviar_datos(traceability, cadena)
        ##print(f"Respuesta de Traceability: {respuesta}")

        enviar_respuesta(plc, respuesta)
        ##print(f"Respuesta enviada al PLC: {respuesta}")

        if respuesta.strip() != "PASSED":
            break

## Programa principal
if __name__ == "__main__":

    servidor = crear_servidor()
    ip, puerto = servidor.getsockname()
    ##print("AMC MEDIATOR")
    ##print(f"Servidor escuchando en {ip}:{puerto}")

    try:
        ##print("\nEsperando conexión del PLC...")

        while True:

            try:
                plc, direccion = servidor.accept()

            except socket.timeout:
                continue

            traceability = None

            try:

                plc.settimeout(1)
                ##print(f"PLC conectado: {direccion}")

                traceability = conectar_servidor()
                ##print("Conexión con Traceability establecida")

                for cadena_plc in recibir_datos(plc):

                    ##print("\n" + "=" * 80)
                    ##print(f"Cadena recibida del PLC: {repr(cadena_plc)}")
                    procesar_cadena(plc, traceability, cadena_plc)

            except OSError as e:
                #print(f"Error de comunicación: {e}")
                pass

            except (ValueError, KeyError, IndexError) as e:
                #print(f"Error de traducción o configuración: {e}")
                pass

            finally:

                plc.close()

                ##print("PLC desconectado")

                if traceability is not None:

                    traceability.close()

                    ##print("Traceability desconectado")

            #print("\nEsperando conexión del PLC...")

    except KeyboardInterrupt:
        #print("\nMediador detenido manualmente")
        pass

    finally:
        servidor.close()
        #print("Servidor cerrado")