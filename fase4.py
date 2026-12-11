# Universidad Nacional Abierta y a Distancia - UNAD
# Curso: Programación - 213023
# Fase 4 - Componente práctico
# Estudiante: Wilfer José Ledesma Arrieta
# Sistema Integral de Gestión - Software FJ

# Importación de las librerías necesarias
from abc import ABC, abstractmethod
from pathlib import Path
import logging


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


# Punto de entrada del programa
if __name__ == "__main__":
    main()
