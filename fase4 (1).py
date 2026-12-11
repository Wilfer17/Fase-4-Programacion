# Universidad Nacional Abierta y a Distancia - UNAD
# Curso: Programación - 213023
# Fase 4 - Componente práctico
# Estudiante: Wilfer José Ledesma Arrieta
# Sistema Integral de Gestión - Software FJ

# Importación de las librerías necesarias
from abc import ABC, abstractmethod
from pathlib import Path
import logging
import re


# Excepción general del sistema
class SistemaError(Exception):
    pass


# Excepción para datos incorrectos
class DatosInvalidosError(SistemaError):
    pass


# Excepción para servicios no disponibles
class ServicioNoDisponibleError(SistemaError):
    pass


# Excepción para reservas incorrectas
class ReservaInvalidaError(SistemaError):
    pass


# Excepción para operaciones no permitidas
class OperacionNoPermitidaError(SistemaError):
    pass


# Clase abstracta que representa las entidades del sistema
class Entidad(ABC):

    # Método que deberán implementar las clases hijas
    @abstractmethod
    def mostrar_informacion(self):
        pass


# Clase que representa a un cliente de la empresa
class Cliente(Entidad):

    def __init__(self, identificacion, nombre, correo, telefono):
        # Valida los datos antes de guardarlos como atributos privados
        if not isinstance(identificacion, str) or not identificacion.strip().isdigit():
            raise DatosInvalidosError("La identificación debe contener números.")
        if not isinstance(nombre, str) or not nombre.strip() or not any(c.isalpha() for c in nombre):
            raise DatosInvalidosError("El nombre no es válido.")
        if not isinstance(correo, str) or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", correo.strip()):
            raise DatosInvalidosError("El correo electrónico no es válido.")
        if not isinstance(telefono, str) or not telefono.strip().isdigit() or not 7 <= len(telefono.strip()) <= 15:
            raise DatosInvalidosError("El teléfono debe tener entre 7 y 15 dígitos.")

        self.__identificacion = identificacion.strip()
        self.__nombre = nombre.strip()
        self.__correo = correo.strip()
        self.__telefono = telefono.strip()

    # Permite consultar la identificación sin modificarla directamente
    @property
    def identificacion(self):
        return self.__identificacion

    @property
    def nombre(self):
        return self.__nombre

    # Implementa el método abstracto de Entidad
    def mostrar_informacion(self):
        return (f"Cliente: {self.__nombre} | ID: {self.__identificacion} | "
                f"Correo: {self.__correo} | Teléfono: {self.__telefono}")


# Registra un cliente en la lista interna y evita duplicados
def registrar_cliente(clientes, identificacion, nombre, correo, telefono):
    cliente = Cliente(identificacion, nombre, correo, telefono)
    if any(c.identificacion == cliente.identificacion for c in clientes):
        raise DatosInvalidosError("Ya existe un cliente con esa identificación.")
    clientes.append(cliente)
    return cliente


# Prueba temporal del registro con datos ficticios
def probar_clientes():
    clientes = []
    casos = [
        ("1001", "Ana Pérez", "ana@example.com", "3001234567"),
        ("1002", "Luis Gómez", "correo-invalido", "3001234568"),
        ("1001", "Ana Pérez", "ana@example.com", "3001234567"),
        ("1003", "Luis Gómez", "luis@example.com", "3001234568")
    ]
    for datos in casos:
        try:
            cliente = registrar_cliente(clientes, *datos)
        except DatosInvalidosError as error:
            print(f"Error: {error}")
            logging.error("Registro de cliente rechazado: %s", error)
        else:
            print(cliente.mostrar_informacion())
            logging.info("Cliente registrado correctamente")
    print(f"Total de clientes registrados: {len(clientes)}")


# Función para configurar el registro de eventos y errores
def configurar_logs():

    # Ubicación del archivo de registro
    ruta = Path(__file__).resolve().parent / "sistema.log"

    # Formato de los mensajes registrados
    formato = "%(asctime)s - %(levelname)s - %(message)s"

    try:
        # Configuración del archivo de logs
        logging.basicConfig(
            filename=ruta,
            level=logging.INFO,
            format=formato,
            encoding="utf-8"
        )

    except OSError as error:
        # Permite continuar si no se puede crear el archivo
        logging.basicConfig(
            level=logging.INFO,
            format=formato
        )

        logging.error(
            "No se pudo crear el archivo de logs: %s", error
        )


# Función principal del sistema
def main():

    # Inicia la configuración de los registros
    configurar_logs()

    # Presentación inicial del programa
    print("=" * 45)
    print("                 SOFTWARE FJ")
    print("     Sistema Integral de Gestión")
    print("=" * 45)
    print("Sistema iniciado correctamente.")

    # Registra el inicio del programa
    logging.info("Sistema iniciado correctamente")

    # Ejecuta las pruebas de registro de clientes
    probar_clientes()


# Punto de entrada del programa
if __name__ == "__main__":
    main()
