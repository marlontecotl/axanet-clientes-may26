# ============================================================================
# ARCHIVO: src/app.py
# QUÉ HACE: Punto de entrada de la aplicación. Implementa la interfaz CLI
# (Command Line Interface) — el menú interactivo en terminal.
# POR QUÉ EXISTE: Separar la "UI" (cómo el usuario interactúa) de la
# "lógica" (qué hace el programa). Si mañana queremos
# cambiar a una interfaz web (Flask/FastAPI), solo este
# archivo se reemplaza; gestor.py y cliente.py no cambian.
# ============================================================================

"""
Aplicación principal: menú interactivo CLI para AXANET.

Permite al usuario hacer CRUD de clientes desde la terminal.

PATRÓN: cada acción del menú es una función separada (crear_cliente,
listar_clientes, etc.). Esto se llama "command pattern". Hace el código
más legible y testeable.
"""

# 'sys' lo usamos para sys.exit() que termina el programa con un código.
# Exit code 0 = éxito, 1+ = error. Importante para CI/CD: los scripts
# pueden verificar si el programa terminó bien.
import sys

# Import relativo desde el mismo paquete (src/).
# El '.' significa "del paquete actual".
from .gestor import GestorClientes


def mostrar_menu() -> None:
    """
    Imprime el menú principal en la terminal.

    -> None significa que esta función no retorna nada (solo imprime).
    """
    # "\n" = nueva línea. Lo agregamos para separar visualmente del comando anterior.
    # "=" * 50 = repite el carácter "=" 50 veces. Crea una línea decorativa.
    print("\n" + "=" * 50)
    print("  AXANET - Gestión de Clientes")
    print("=" * 50)
    print("1. Crear cliente")
    print("2. Listar todos los clientes")
    print("3. Buscar cliente por ID")
    print("4. Modificar cliente")
    print("5. Eliminar cliente")
    print("6. Salir")
    print("-" * 50)


def crear_cliente(gestor: GestorClientes) -> None:
    """
    Solicita datos al usuario y crea un cliente.

    'gestor: GestorClientes' = recibe una instancia del gestor por parámetro.
    Esto se llama "dependency injection": en vez de crear el gestor adentro
    de cada función, lo pasamos como parámetro. Pros: más fácil de testear.
    """
    print("\n--- CREAR CLIENTE ---")

    # try/except envuelve TODO el flujo de crear cliente.
    # Si CUALQUIER cosa lanza ValueError (validación), lo capturamos y
    # mostramos un mensaje amigable en vez de hacer crash.
    try:
        # input() pausa el programa y espera que el usuario escriba algo.
        # .strip() quita espacios al inicio y final (si el usuario tipea "  Juan  ").
        nombre = input("Nombre: ").strip()
        correo = input("Correo: ").strip()
        telefono = input("Teléfono (10 dígitos): ").strip()
        direccion = input("Dirección: ").strip()

        # Llamamos al gestor para que cree el cliente.
        # Si los datos son inválidos, gestor.crear() llama a Cliente() que
        # lanza ValueError. Lo capturamos abajo.
        cliente = gestor.crear(nombre, correo, telefono, direccion)

        # f-string para mostrar el cliente recién creado.
        # cliente.__str__() se llama automáticamente al usarlo en f-string.
        print(f"\n✓ Cliente creado: {cliente}")

    # 'as e' guarda el objeto de excepción en la variable 'e'.
    # str(e) o {e} en f-string nos da el mensaje del error.
    except ValueError as e:
        # ✗ es el carácter X de "no". Lo usamos para feedback visual.
        # No se quema el programa: simplemente avisamos y volvemos al menú.
        print(f"\n✗ Error: {e}")


def listar_clientes(gestor: GestorClientes) -> None:
    """Lista todos los clientes en formato de tabla simple."""
    print("\n--- LISTA DE CLIENTES ---")

    # Pedimos al gestor la lista completa.
    # Recordar: .listar_todos() retorna una COPIA, no la lista original.
    clientes = gestor.listar_todos()

    # 'if not clientes' es True si la lista está vacía.
    # Es más pythónico que 'if len(clientes) == 0'.
    if not clientes:
        print("(No hay clientes registrados)")
        return  # Salir temprano de la función

    # Iteramos sobre cada cliente y lo mostramos en una línea.
    # 'c' es solo un alias corto para el cliente actual del loop.
    for c in clientes:
        # | separa los campos visualmente; queda como una tabla simple.
        print(f"  {c.id} | {c.nombre} | {c.correo} | {c.telefono}")

    # Total al final, útil para confirmar cuántos hay.
    print(f"\nTotal: {len(clientes)} cliente(s)")


def buscar_cliente(gestor: GestorClientes) -> None:
    """Busca y muestra un cliente específico por ID."""
    # Pedir el ID. .strip() limpia espacios accidentales.
    cliente_id = input("ID del cliente: ").strip()

    # gestor.obtener_por_id() retorna el cliente, o None si no existe.
    cliente = gestor.obtener_por_id(cliente_id)

    # 'if cliente' es True si NO es None (encontrado).
    if cliente:
        print(f"\nEncontrado: {cliente}")
        # Mostrar campos adicionales no incluidos en __str__.
        print(f"  Dirección: {cliente.direccion}")
        print(f"  Creado: {cliente.fecha_creacion}")
    else:
        # 'else' = el cliente era None = no encontrado.
        print(f"\n✗ No se encontró cliente con ID {cliente_id}")


def modificar_cliente(gestor: GestorClientes) -> None:
    """
    Modifica los datos de un cliente.

    Permite UPDATES PARCIALES: el usuario puede dejar campos en blanco
    y solo se modifican los campos que llene.
    """
    cliente_id = input("ID del cliente a modificar: ").strip()
    cliente = gestor.obtener_por_id(cliente_id)

    # Si no existe, salir.
    if not cliente:
        print(f"\n✗ Cliente no encontrado")
        return

    # Mostrar el cliente actual para que el usuario sepa qué está modificando.
    print(f"\nCliente actual: {cliente}")
    print("Deja vacío para mantener el valor actual.\n")

    # Acumulamos los cambios en este diccionario.
    # Solo agregamos campos que el usuario realmente llenó.
    datos = {}

    # Para cada campo, mostramos el valor actual entre [corchetes] como guía.
    # Si el usuario solo presiona Enter, input() retorna "" (string vacío).
    # 'if nuevo_X' es False si está vacío, así que NO agregamos al dict.
    nuevo_nombre = input(f"Nuevo nombre [{cliente.nombre}]: ").strip()
    if nuevo_nombre:
        datos["nombre"] = nuevo_nombre

    nuevo_correo = input(f"Nuevo correo [{cliente.correo}]: ").strip()
    if nuevo_correo:
        datos["correo"] = nuevo_correo

    nuevo_tel = input(f"Nuevo teléfono [{cliente.telefono}]: ").strip()
    if nuevo_tel:
        datos["telefono"] = nuevo_tel

    nueva_dir = input(f"Nueva dirección [{cliente.direccion}]: ").strip()
    if nueva_dir:
        datos["direccion"] = nueva_dir

    # Si el dict 'datos' está vacío, el usuario no quiso modificar nada.
    if not datos:
        print("Sin cambios.")
        return

    # Aplicar los cambios.
    # Si los datos son inválidos (ej. teléfono con letras), lanza ValueError.
    try:
        gestor.actualizar(cliente_id, datos)
        print(f"\n✓ Cliente actualizado")
    except ValueError as e:
        print(f"\n✗ Error: {e}")


def eliminar_cliente(gestor: GestorClientes) -> None:
    """Elimina un cliente por ID."""
    cliente_id = input("ID del cliente a eliminar: ").strip()

    # gestor.eliminar() retorna bool: True si eliminó, False si no encontró.
    # Usamos directamente el bool en el if para hacer decisión.
    if gestor.eliminar(cliente_id):
        print(f"\n✓ Cliente eliminado")
    else:
        print(f"\n✗ Cliente no encontrado")


def main():
    """
    Punto de entrada principal de la aplicación.

    'main' es nombre convencional para "función principal".
    Esta función es la primera que se ejecuta cuando alguien corre el programa.
    """
    # Crear el gestor. Esto carga clientes existentes desde data/clientes.json.
    gestor = GestorClientes()

    # 'while True' = bucle infinito hasta que rompamos con break o sys.exit().
    # Es el patrón estándar para apps interactivas (CLI, juegos, etc.).
    while True:
        # Cada iteración: mostrar menú, pedir opción, ejecutar.
        mostrar_menu()
        opcion = input("Opción (1-6): ").strip()

        # Patrón "dispatcher": cada opción dispara una función diferente.
        # 'if/elif/elif/.../else' es la forma clásica.
        # En Python 3.10+ se puede usar 'match/case' (más limpio).
        if opcion == "1":
            crear_cliente(gestor)
        elif opcion == "2":
            listar_clientes(gestor)
        elif opcion == "3":
            buscar_cliente(gestor)
        elif opcion == "4":
            modificar_cliente(gestor)
        elif opcion == "5":
            eliminar_cliente(gestor)
        elif opcion == "6":
            print("\n¡Hasta luego!")
            # sys.exit(0) = terminar el programa con código de salida 0.
            # En Linux/CI/CD, 0 significa "todo bien".
            sys.exit(0)
        else:
            # Cualquier otra cosa (letras, número fuera de rango, etc.).
            print("\n✗ Opción inválida")


# ============================================================================
# ENTRY POINT: este código solo se ejecuta si el archivo se llama directamente.
# ============================================================================
# __name__ es una variable mágica de Python.
# - Si ejecutas 'python -m src.app', __name__ = "__main__" → se ejecuta main()
# - Si OTRO archivo hace 'from src.app import algo', __name__ = "src.app" → NO se ejecuta
#
# Esto permite que el archivo sea reutilizable como módulo Y ejecutable como script.
# Es una convención que SIEMPRE deben usar en sus scripts.
if __name__ == "__main__":
    main()
