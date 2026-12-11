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
import math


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
        if not isinstance(nombre, str) or not nombre.strip() or not any(c.isalpha() for c in nombre) or not all(c.isalpha() or c in " -'’" for c in nombre):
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
    logging.info("Cliente registrado: %s", cliente.identificacion)
    return cliente



# Valida números positivos y evita valores infinitos o no numéricos.
def numero_valido(valor, campo, minimo=0, permitir_cero=False):
    try:
        if isinstance(valor, bool):
            raise ValueError("No se aceptan valores booleanos")
        numero = float(valor)
    except (ValueError, TypeError, OverflowError) as error:
        raise DatosInvalidosError(f"{campo}: debe ser un número válido.") from error
    if not math.isfinite(numero) or numero < minimo or (numero == minimo and not permitir_cero):
        raise DatosInvalidosError(f"{campo}: valor fuera del rango permitido.")
    return numero


# Clase abstracta que reúne los datos comunes de los servicios.
class Servicio(Entidad):
    def __init__(self, codigo, nombre, tarifa, disponible=True):
        if not isinstance(codigo, str) or not codigo.strip():
            raise DatosInvalidosError("El código del servicio es obligatorio.")
        if not isinstance(nombre, str) or not nombre.strip():
            raise DatosInvalidosError("El nombre del servicio es obligatorio.")
        if not isinstance(disponible, bool):
            raise DatosInvalidosError("La disponibilidad debe ser verdadera o falsa.")
        self._codigo = codigo.strip()
        self._nombre = nombre.strip()
        self._tarifa = numero_valido(tarifa, "Tarifa")
        self._disponible = disponible

    @property
    def codigo(self):
        return self._codigo

    @property
    def disponible(self):
        return self._disponible

    @abstractmethod
    def validar_parametros(self, duracion):
        pass

    @abstractmethod
    def calcular_costo(self, duracion, descuento=0, impuesto=0):
        pass

    # Aplica porcentajes opcionales al costo base.
    def _total(self, base, descuento, impuesto):
        descuento = numero_valido(descuento, "Descuento", permitir_cero=True)
        impuesto = numero_valido(impuesto, "Impuesto", permitir_cero=True)
        if descuento > 100 or impuesto > 100:
            raise DatosInvalidosError("Los porcentajes deben estar entre 0 y 100.")
        total = base * (1 - descuento / 100) * (1 + impuesto / 100)
        if not math.isfinite(total):
            raise DatosInvalidosError("El costo calculado excede el rango permitido.")
        return round(total, 2)

    def _validar_duracion(self, duracion):
        if not self.disponible:
            raise ServicioNoDisponibleError("El servicio no está disponible.")
        return numero_valido(duracion, "Duración")


# Servicio de reserva de salas, cobrado por hora.
class Sala(Servicio):
    def validar_parametros(self, duracion):
        return self._validar_duracion(duracion)

    def calcular_costo(self, duracion, descuento=0, impuesto=0):
        horas = self.validar_parametros(duracion)
        return self._total(horas * self._tarifa, descuento, impuesto)

    def mostrar_informacion(self):
        return f"{self.codigo} | Sala: {self._nombre} | ${self._tarifa:,.2f}/hora"


# Alquiler de equipos, cobrado por día completo.
class Equipo(Servicio):
    def validar_parametros(self, duracion):
        dias = self._validar_duracion(duracion)
        if not dias.is_integer():
            raise DatosInvalidosError("El alquiler requiere días completos.")
        return dias

    def calcular_costo(self, duracion, descuento=0, impuesto=0):
        dias = self.validar_parametros(duracion)
        return self._total(dias * self._tarifa, descuento, impuesto)

    def mostrar_informacion(self):
        return f"{self.codigo} | Equipo: {self._nombre} | ${self._tarifa:,.2f}/día"


# Asesoría especializada, cobrada por hora con mínimo de una hora.
class Asesoria(Servicio):
    def validar_parametros(self, duracion):
        horas = self._validar_duracion(duracion)
        if horas < 1:
            raise DatosInvalidosError("La asesoría requiere al menos una hora.")
        return horas

    def calcular_costo(self, duracion, descuento=0, impuesto=0):
        horas = self.validar_parametros(duracion)
        return self._total(horas * self._tarifa, descuento, impuesto)

    def mostrar_informacion(self):
        return f"{self.codigo} | Asesoría: {self._nombre} | ${self._tarifa:,.2f}/hora"


# Registra servicios en memoria y evita códigos repetidos.
def registrar_servicio(servicios, servicio):
    if not isinstance(servicio, Servicio):
        raise DatosInvalidosError("Se requiere un servicio válido.")
    if any(s.codigo == servicio.codigo for s in servicios):
        raise DatosInvalidosError("El código del servicio ya existe.")
    servicios.append(servicio)
    logging.info("Servicio registrado: %s", servicio.codigo)
    return servicio



# Representa una reserva y controla sus cambios de estado.
class Reserva(Entidad):
    def __init__(self, codigo, cliente, servicio, duracion, descuento=0, impuesto=0):
        if not isinstance(codigo, str) or not codigo.strip():
            raise ReservaInvalidaError("El código de reserva es obligatorio.")
        if not isinstance(cliente, Cliente) or not isinstance(servicio, Servicio):
            raise ReservaInvalidaError("Cliente o servicio inválido.")
        self.__codigo = codigo.strip()
        self.__cliente = cliente
        self.__servicio = servicio
        self.__duracion = servicio.validar_parametros(duracion)
        self.__costo = servicio.calcular_costo(self.__duracion, descuento, impuesto)
        self.__estado = "Pendiente"

    @property
    def codigo(self):
        return self.__codigo

    @property
    def estado(self):
        return self.__estado

    def confirmar(self):
        if self.__estado != "Pendiente":
            raise OperacionNoPermitidaError("Solo se confirman reservas pendientes.")
        self.__servicio.validar_parametros(self.__duracion)
        self.__estado = "Confirmada"
        logging.info("Reserva %s confirmada", self.codigo)

    def cancelar(self):
        if self.__estado not in ("Pendiente", "Confirmada"):
            raise OperacionNoPermitidaError("La reserva no se puede cancelar.")
        self.__estado = "Cancelada"
        logging.info("Reserva %s cancelada", self.codigo)

    def procesar(self):
        if self.__estado != "Confirmada":
            raise OperacionNoPermitidaError("La reserva debe estar confirmada.")
        self.__servicio.validar_parametros(self.__duracion)
        self.__estado = "Procesada"
        logging.info("Reserva %s procesada", self.codigo)
        return self.__costo

    def mostrar_informacion(self):
        return (f"Reserva {self.codigo} | {self.__cliente.nombre} | "
                f"Servicio {self.__servicio.codigo} | Duración: {self.__duracion:g} | "
                f"Costo: ${self.__costo:,.2f} | {self.estado}")


# Administra las colecciones de objetos en memoria.
class SistemaGestion:
    def __init__(self):
        self.__clientes = []
        self.__servicios = []
        self.__reservas = []

    def agregar_cliente(self, identificacion, nombre, correo, telefono):
        return registrar_cliente(self.__clientes, identificacion, nombre, correo, telefono)

    def agregar_servicio(self, servicio):
        return registrar_servicio(self.__servicios, servicio)

    # Busca una entidad por su identificador sin exponer la lista interna.
    def _buscar(self, lista, atributo, codigo):
        if not isinstance(codigo, str) or not codigo.strip():
            raise DatosInvalidosError("El identificador es obligatorio.")
        for elemento in lista:
            if getattr(elemento, atributo) == codigo.strip():
                return elemento
        raise DatosInvalidosError(f"No se encontró el registro {codigo}.")

    def crear_reserva(self, codigo, identificacion, servicio, duracion, descuento=0, impuesto=0):
        if not isinstance(codigo, str) or not codigo.strip():
            raise ReservaInvalidaError("El código de reserva es obligatorio.")
        if any(r.codigo == codigo.strip() for r in self.__reservas):
            raise ReservaInvalidaError("El código de reserva ya existe.")
        cliente = self._buscar(self.__clientes, "identificacion", identificacion)
        servicio = self._buscar(self.__servicios, "codigo", servicio)
        reserva = Reserva(codigo, cliente, servicio, duracion, descuento, impuesto)
        self.__reservas.append(reserva)
        logging.info("Reserva %s creada", reserva.codigo)
        return reserva

    def buscar_reserva(self, codigo):
        return self._buscar(self.__reservas, "codigo", codigo)

    def listar_clientes(self):
        return tuple(self.__clientes)

    def listar_servicios(self):
        return tuple(self.__servicios)

    def listar_reservas(self):
        return tuple(self.__reservas)


# Ejecuta una operación y registra su resultado sin detener las demás.
def ejecutar_operacion(nombre, operacion):
    try:
        resultado = operacion()
    except (SistemaError, TypeError, ValueError) as error:
        logging.exception("%s: %s", nombre, error)
        print(f"{nombre}: Error: {error}")
    else:
        logging.info("%s: operación exitosa", nombre)
        print(f"{nombre}: operación exitosa")
        return resultado
    finally:
        logging.info("Fin de operación: %s", nombre)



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


# Ejecuta casos independientes y comprueba el resultado esperado.
def simulaciones():
    sistema = SistemaGestion()
    casos = [
        ("Cliente válido", lambda: sistema.agregar_cliente("1001", "Ana Pérez", "ana@example.com", "3001234567"), None),
        ("Correo inválido", lambda: sistema.agregar_cliente("1002", "Luis Gómez", "correo", "3001234568"), DatosInvalidosError),
        ("Cliente duplicado", lambda: sistema.agregar_cliente("1001", "Ana Pérez", "ana@example.com", "3001234567"), DatosInvalidosError),
        ("Segundo cliente válido", lambda: sistema.agregar_cliente("1003", "Luis Gómez", "luis@example.com", "3001234568"), None),
        ("Crear sala", lambda: sistema.agregar_servicio(Sala("S01", "Sala principal", 30000)), None),
        ("Crear equipo", lambda: sistema.agregar_servicio(Equipo("E01", "Proyector", 50000)), None),
        ("Crear asesoría", lambda: sistema.agregar_servicio(Asesoria("A01", "Soporte", 40000)), None),
        ("Tarifa negativa", lambda: Sala("S02", "Sala auxiliar", -1), DatosInvalidosError),
        ("Servicio no disponible", lambda: sistema.agregar_servicio(Sala("S03", "Sala cerrada", 20000, False)), None),
        ("Reserva válida", lambda: sistema.crear_reserva("R01", "1001", "S01", 2, 10, 19), None),
        ("Reserva duplicada", lambda: sistema.crear_reserva("R01", "1001", "S01", 2), ReservaInvalidaError),
        ("Reserva no disponible", lambda: sistema.crear_reserva("R02", "1001", "S03", 2), ServicioNoDisponibleError),
        ("Duración con letras", lambda: sistema.crear_reserva("R03", "1001", "S01", "abc"), DatosInvalidosError),
        ("Duración infinita", lambda: sistema.crear_reserva("R03", "1001", "S01", "inf"), DatosInvalidosError),
        ("Confirmar reserva", lambda: sistema.buscar_reserva("R01").confirmar(), None),
        ("Procesar reserva", lambda: sistema.buscar_reserva("R01").procesar(), None),
        ("Cancelar reserva procesada", lambda: sistema.buscar_reserva("R01").cancelar(), OperacionNoPermitidaError),
        ("Reserva de equipo", lambda: sistema.crear_reserva("R04", "1003", "E01", 2), None),
        ("Cancelar reserva pendiente", lambda: sistema.buscar_reserva("R04").cancelar(), None),
        ("Reserva de asesoría", lambda: sistema.crear_reserva("R05", "1003", "A01", 1), None),
    ]
    correctas = 0
    for i, (nombre, operacion, esperado) in enumerate(casos, 1):
        try:
            resultado = operacion()
        except Exception as error:
            logging.exception("Simulación %s: %s", nombre, error)
            correcto = esperado is not None and isinstance(error, esperado)
            print(f"{i}. {nombre}: {error}")
        else:
            correcto = esperado is None
            if isinstance(resultado, Entidad):
                print(resultado.mostrar_informacion())
            print(f"{i}. {nombre}: operación realizada")
        finally:
            logging.info("Fin de simulación %s", nombre)
        print("Resultado:", "CORRECTO" if correcto else "FALLO")
        correctas += int(correcto)
    print(f"Simulaciones correctas: {correctas}/{len(casos)}")
    return correctas == len(casos)


# Solicita los datos necesarios para crear un servicio.
def nuevo_servicio(sistema):
    tipos = {"1": Sala, "2": Equipo, "3": Asesoria}
    tipo = input("1. Sala  2. Equipo  3. Asesoría: ").strip()
    if tipo not in tipos:
        raise DatosInvalidosError("Tipo de servicio inválido.")
    codigo = input("Código: ")
    nombre = input("Nombre: ")
    tarifa = input("Tarifa por hora o día: ")
    disponible = input("Disponible (s/n): ").strip().lower()
    if disponible not in ("s", "n"):
        raise DatosInvalidosError("Ingrese s o n.")
    return sistema.agregar_servicio(tipos[tipo](codigo, nombre, tarifa, disponible == "s"))


# Muestra los objetos registrados mediante polimorfismo.
def listar(elementos):
    if not elementos:
        print("No hay registros.")
    for elemento in elementos:
        print(elemento.mostrar_informacion())


# Menú principal: los datos se mantienen en memoria durante la sesión.
def main():
    configurar_logs()
    logging.info("Sistema iniciado")
    sistema = SistemaGestion()
    while True:
        print("\n=== SOFTWARE FJ ===")
        print("1. Registrar cliente\n2. Registrar servicio\n3. Crear reserva")
        print("4. Confirmar reserva\n5. Cancelar reserva\n6. Procesar reserva")
        print("7. Listar clientes\n8. Listar servicios\n9. Listar reservas")
        print("10. Ejecutar simulaciones\n0. Salir")
        try:
            opcion = input("Seleccione una opción: ").strip()
            if opcion == "0":
                break
            if opcion == "1":
                resultado = sistema.agregar_cliente(input("Identificación: "), input("Nombre: "), input("Correo: "), input("Teléfono: "))
                print(resultado.mostrar_informacion())
            elif opcion == "2":
                print(nuevo_servicio(sistema).mostrar_informacion())
            elif opcion == "3":
                resultado = sistema.crear_reserva(input("Código de reserva: "), input("Identificación del cliente: "), input("Código de servicio: "), input("Duración (horas o días): "), input("Descuento % (0 si no aplica): "), input("Impuesto % (0 si no aplica): "))
                print(resultado.mostrar_informacion())
            elif opcion in ("4", "5", "6"):
                reserva = sistema.buscar_reserva(input("Código de reserva: "))
                if opcion == "4":
                    reserva.confirmar()
                elif opcion == "5":
                    reserva.cancelar()
                else:
                    print(f"Total procesado: ${reserva.procesar():,.2f}")
                print(reserva.mostrar_informacion())
            elif opcion == "7":
                listar(sistema.listar_clientes())
            elif opcion == "8":
                listar(sistema.listar_servicios())
            elif opcion == "9":
                listar(sistema.listar_reservas())
            elif opcion == "10":
                simulaciones()
            else:
                raise DatosInvalidosError("Opción inválida.")
        except (EOFError, KeyboardInterrupt):
            logging.info("Sesión interrumpida por el usuario")
            break
        except Exception as error:
            logging.exception("Error de operación: %s", error)
            print(f"Error: {error}")
        else:
            logging.info("Opción %s ejecutada", opcion)
        finally:
            logging.info("Fin de interacción")
    logging.info("Sistema cerrado")
    print("Hasta pronto.")


if __name__ == "__main__":
    main()
