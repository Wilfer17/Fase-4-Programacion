# Sistema Integral de Gestión - Software FJ

## Información académica

- Universidad Nacional Abierta y a Distancia (UNAD)
- Programa: Ingeniería de Sistemas
- Curso: Programación (213023)
- Fase 4: Componente práctico - Prácticas simuladas
- Estudiante: Wilfer José Ledesma Arrieta

## Descripción

Este proyecto permite registrar clientes, gestionar servicios de salas, alquiler de equipos y asesorías especializadas, y crear, confirmar, cancelar y procesar reservas. Se desarrolla en Python mediante programación orientada a objetos y una interfaz por consola.

## Requisitos y ejecución

Se recomienda Python 3.9 o superior. No se necesitan librerías externas ni bases de datos.

1. Descargar el archivo `fase4.py`.
2. Abrirlo en Visual Studio Code o en una terminal.
3. Ejecutar el siguiente comando:

```bash
python fase4.py
```

4. Seleccionar una opción del menú. La opción 10 ejecuta las 20 simulaciones y la opción 0 permite salir.

## Estructura del programa

- `Entidad`: clase abstracta general.
- `Cliente`: encapsulación y validación de datos personales.
- `Servicio`: clase abstracta para los servicios.
- `Sala`, `Equipo` y `Asesoria`: clases especializadas con métodos sobrescritos para validar parámetros y calcular costos.
- `Reserva`: gestión de duración, costo y estados de la reserva.
- `SistemaGestion`: administración de clientes, servicios y reservas mediante listas internas.

El cálculo de costos admite parámetros opcionales para descuentos e impuestos. Las salas y asesorías se cobran por horas y los equipos por días completos.

## Manejo de excepciones

El programa utiliza excepciones personalizadas, bloques try/except/else/finally y encadenamiento de excepciones. Los eventos y errores se registran en `sistema.log`, generado automáticamente junto al programa. Si no se puede crear el archivo, se utiliza la consola como alternativa.

Los datos se mantienen en memoria durante la ejecución y no se conservan al cerrar el programa. Las simulaciones utilizan datos ficticios y una instancia independiente del sistema.

## Pruebas

La opción 10 incluye 20 casos válidos e inválidos, entre ellos registros duplicados, correos incorrectos, tarifas negativas, servicios no disponibles, duraciones inválidas y cambios de estado de las reservas. En la revisión realizada se obtuvieron 20 de 20 resultados esperados.

## Referencia

Python Software Foundation. (s. f.). *Errores y excepciones*. https://docs.python.org/es/3.12/tutorial/errors.html
