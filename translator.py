import json
from pathlib import Path

def construir_commit(numero_serie, atributos, comando):
    ruta = Path(__file__).with_name("config.json")

    with open(ruta, encoding="utf-8") as archivo:
        config = json.load(archivo)

    equivalencias = config["commands"][comando]["mapping"]

    datos = {}

    for atributo in atributos.split(';'):
        nombre, resto = atributo.split(':', 1)
        valor, resto = resto.split('&', 1)
        unidad, resultado = resto.split('%', 1)

        datos[nombre] = (valor.strip(), unidad, resultado)

    commit = ["commit"]

    for fila in equivalencias:
        valor, unidad, resultado = datos[fila["source"]]

        commit.extend([
            fila["measurement"],
            valor,
            "0",
            "0",
            "Numeric",
            unidad,
            resultado,
            "",
            "",
            "",
            "",
            "",
            str(fila["item"])
        ])

    commit.extend([numero_serie, "1/"])
    return ",".join(commit)

def construir_end_process(numero_serie, resultado):
    return f"end_process,{resultado},,,{numero_serie},1/"

def traducir_cadena(cadena):

    campos = cadena.rstrip("\r\n").split(',')
    comando = campos[0]

    if comando == 'rtchk':

        cantidad = int(campos[1])
        numeros_serie = campos[2:-1]

        if len(numeros_serie) != cantidad:
            raise ValueError("La cantidad de números de serie no coincide.")

        return [f"start,{pieza},1/" for pieza in numeros_serie]
    #   
    
    # CMTRQ -> START + COMMIT + END_PROCESS
    elif comando == 'cmtrq':

        cantidad = int(campos[1])
        numeros_serie = campos[4].split(';')
        atributos = campos[5]

        resultado = {"P": "PASSED", "F": "FAILED"}[campos[3]]

        if len(numeros_serie) != cantidad:
            raise ValueError("La cantidad de números de serie no coincide.")

        cadenas = []

        for numero_serie in numeros_serie:

            cadenas.append(
                f"start,{numero_serie},1/"
            )

            cadenas.append(
                construir_commit(numero_serie, atributos, comando)
            )

            # END_PROCESS provisional
            cadenas.append(
                construir_end_process(numero_serie, resultado)
            )

        return cadenas

    # ASSEMBLE
    elif comando == 'assemble':

        if len(campos) == 4:

            unidad = campos[1]
            componente = campos[2]

            return [f"component,{componente},{unidad},1/"]

        elif len(campos) == 7:

            cantidad = int(campos[1])
            numeros_serie = campos[3].split(';')
            atributos = campos[4]

            if len(numeros_serie) != cantidad:
                raise ValueError("La cantidad de números de serie no coincide.")

            resultado = "PASSED"

            for atributo in atributos.split(';'):

                if atributo.split('%', 1)[1].strip() != "PASS":
                    resultado = "FAILED"
                    break

            cadenas = []
            for numero_serie in numeros_serie:

                cadenas.append(
                    f"start,{numero_serie},1/"
                )

                cadenas.append(
                    construir_commit(numero_serie, atributos, comando)
                )

                # END_PROCESS provisional
                cadenas.append(
                    construir_end_process(numero_serie, resultado)
                )

            return cadenas

    elif comando == 'modelos':
        cantidad = int(campos[1])
        modelos = campos[2:-1]

        if len(modelos) != cantidad:
            raise ValueError("La cantidad de modelos no coincide.")

        return [f"new_model,{modelo},1/" for modelo in modelos]

    raise ValueError(f"Comando no reconocido: {comando}")

## Pruebas
# if __name__ == "__main__":
#     pruebas = [

#         "rtchk,3,102938,123,321,1\r",

#         # "cmtrq,1,3,P,12345678,"
#         # "Torque11_01:0.90&Nm%PASS;"
#         # "Torque11_02:0.93&Nm%PASS;"
#         # "Torque11_03:0.23&Nm%PASS,OK,1\r",

#         # "cmtrq,1,3,F,12345678,"
#         # "Torque11_01:0.90&Nm%PASS;"
#         # "Torque11_02:0.93&Nm%FAIL;"
#         # "Torque11_03:0.23&Nm%PASS,NOK,1\r",

#         # "assemble,12345678,3359101159349A,1\r",

#         # "assemble,2,3,1234567899;3359101159349A,"
#         # "Altura_Servo:150&mm%PASS;"
#         # "Vel_Aprox:800000&pulse/seg%PASS;"
#         # "Distancia_Final:170.50&mm%PASS,PZA_OK,1\r",

#         # "assemble,1,3,3359101159349A,"
#         # "Altura_Servo:150&mm%PASS;"
#         # "Vel_Aprox:800000&pulse/seg%FAIL;"
#         # "Distancia_Final:170.50&mm%PASS,PZA_NOK,1\r",

#         # "modelos,1,Modelo_A,1/",

#         # "modelos,2,Modelo_A,Modelo_B,1/",

#         # "modelos,3,Modelo_A,Modelo_B,Modelo_C,1/",
#     ]

#     for prueba in pruebas:
#         print("Cadena recibida:")
#         print(repr(prueba))
#         print("\nCadenas generadas:")

#         for cadena in traducir_cadena(prueba):
#             print(cadena)

## Si se recibe assmemble, se debe armar end process.
#crear commits con cmtrq para cada start (como en assemble)
# armar end process

##Transformar la cadena
##convierte la recibida en las necesarias: start,commit,end_process.

#assemble,#unidad,componente,1/r -------> component,#componente,padre_1/

#assemble,2,3,N_Parte_Robot,componente,Torque11_01:0.90&Nm%PASS;Torque11_02:0.93&Nm%PASS;Torque11_03:0.23&Nm%PASS,OK,1\r -->

#flujo: rtchk ---> modelos ---> unit ---> 

#assemble,2,3,3359101159349A;3359101159349B,Altura_Servo:150&mm%PASS;Vel_Aprox:800000&pulse/seg%PASS;Distancia_Final:170.50&mm%PASS,PZA_OK,1\r

#rtchk,#cantidad numeros de serie,numeros de serie...,1/
#rtchk,2,3359101159349A;3359101159349B,1\r