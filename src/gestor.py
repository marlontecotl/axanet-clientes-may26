# ============================================================================
# ARCHIVO: src/gestor.py
# QUÉ HACE: Implementa las operaciones CRUD (Create, Read, Update, Delete)
# para Clientes, con persistencia en archivo JSON.
# POR QUÉ EXISTE: Separar la lógica de "manejar muchos clientes" del modelo
# "qué es un cliente". Esta capa se llama "service" o
# "repository" en arquitecturas profesionales.
# ============================================================================

"""
Módulo gestor: implementa las operaciones CRUD para clientes.

CRUD = Create, Read, Update, Delete. Son las 4 operaciones básicas
que cualquier sistema de gestión de datos debe soportar.

Persistencia = guardar los datos en algún lado para que no se pierdan
cuando el programa se cierra. Aquí usamos archivos JSON; en producción
usaríamos una base de datos (PostgreSQL, MongoDB, etc.).
"""

# ----- IMPORTACIONES -----
# 'json' = librería estándar para leer/escribir archivos JSON.
# JSON (JavaScript Object Notation) es el formato más común para datos
# estructurados. Es legible por humanos y por máquinas.
import json

# 'os' lo importamos por hábito pero en este archivo terminamos usando
# pathlib en su lugar. Lo dejamos por si necesitamos algo de os más adelante.
import os

# 'pathlib.Path' es la forma MODERNA de manejar rutas en Python (Python 3.4+).
# Antes se usaba os.path.join('data', 'file.json'); ahora es Path('data') / 'file.json'.
# Pathlib es más legible y maneja diferencias entre Windows (\) y Linux (/).
from pathlib import Path

# Tipos para anotaciones de funciones (mejora la legibilidad y el autocompletado del IDE).
# List[Cliente] = "lista de objetos Cliente"
# Optional[Cliente] = "un Cliente o None"
# Dict[str, Any] = "diccionario con claves string y valores de cualquier tipo"
from typing import List, Optional, Dict, Any

# Import relativo: el '.' significa "del mismo paquete (carpeta src/)".
# Sin el punto, Python buscaría 'cliente' en el sistema completo y no lo encontraría.
from .cliente import Cliente


class GestorClientes:
    """
    Gestor que implementa CRUD de clientes con persistencia JSON.

    Mantiene una lista de clientes en memoria y la sincroniza con
    el archivo data/clientes.json en cada operación que modifica.

    Patrón usado: REPOSITORY.
    - El "repositorio" abstrae cómo se almacenan los datos.
    - El código que llama a este gestor no sabe (ni le importa) si los
      datos están en JSON, en una BD SQL, o en la nube.
    - Si mañana cambias de JSON a PostgreSQL, solo este archivo cambia;
      el resto del proyecto sigue funcionando igual.
    """

    def __init__(self, ruta_archivo: str = "data/clientes.json"):
        """
        Constructor del gestor.

        Args:
            ruta_archivo: dónde guardar/cargar los clientes en JSON.
                         El '= "data/clientes.json"' es el VALOR POR DEFECTO,
                         se usa si el usuario no especifica otra ruta.
                         Útil para testing: pasamos una ruta temporal en los tests.
        """
        # Convertimos el string a un objeto Path para usar métodos modernos.
        # Path("data/clientes.json") tiene métodos como .exists(), .parent, .mkdir(), etc.
        self.ruta_archivo = Path(ruta_archivo)

        # Inicializamos la lista de clientes en memoria (la "caché").
        # La anotación 'List[Cliente]' es solo para el IDE; en runtime es solo []
        self.clientes: List[Cliente] = []

        # Asegurar que el directorio existe (crearlo si no).
        # self.ruta_archivo.parent extrae el directorio: data/clientes.json → data/
        # mkdir(parents=True, exist_ok=True) significa:
        #   - parents=True: crea también los directorios padre si hace falta
        #     (ej. si pasáramos "data/2026/clientes.json", crea data/ Y data/2026/)
        #   - exist_ok=True: no lanza error si ya existe
        # Sin esto, abrir el archivo lanzaría FileNotFoundError la primera vez.
        self.ruta_archivo.parent.mkdir(parents=True, exist_ok=True)

        # Cargar datos persistidos en memoria al iniciar.
        # Patrón "eager loading": cargamos todo de una vez al inicio.
        # Alternativa: "lazy loading" (cargar solo cuando se necesita).
        self.cargar()

    def cargar(self) -> None:
        """
        Carga clientes desde el archivo JSON a memoria (lista self.clientes).

        Si el archivo no existe (primera ejecución), inicializa lista vacía.
        Si el archivo está corrupto, también empieza vacío pero avisa.
        """
        # Si el archivo no existe (primera vez que se ejecuta el programa),
        # simplemente arrancamos con lista vacía. No es error, es estado inicial.
        if not self.ruta_archivo.exists():
            self.clientes = []
            return  # 'return' temprano: sale de la función aquí mismo.

        # 'try/except' = manejo de errores.
        # Intentamos leer el JSON; si algo falla, capturamos el error con except.
        try:
            # 'with open(...) as f' es un context manager.
            # Asegura que el archivo se cierre AUTOMÁTICAMENTE al salir del bloque,
            # incluso si hay un error. Sin esto, podríamos dejar archivos abiertos
            # ocupando memoria (un "memory leak").
            #
            # 'r' = modo lectura (read)
            # encoding='utf-8' = importante para acentos y ñ.
            #                    Sin esto, en Windows podrías leer mal José o México.
            with open(self.ruta_archivo, 'r', encoding='utf-8') as f:
                # json.load(f) lee el archivo y lo convierte a Python.
                # Si el JSON es [{"id":"1"...}, {"id":"2"...}], retorna lista de dicts.
                datos = json.load(f)

                # List comprehension: por cada diccionario en 'datos',
                # creamos un objeto Cliente con Cliente.desde_dict(d).
                # Es equivalente a:
                #   self.clientes = []
                #   for d in datos:
                #       self.clientes.append(Cliente.desde_dict(d))
                # Pero más conciso y "pythónico".
                self.clientes = [Cliente.desde_dict(d) for d in datos]

        # Capturamos DOS tipos de errores específicos.
        # Mejor que 'except Exception' porque solo manejamos lo que entendemos.
        # 'json.JSONDecodeError': el archivo no es JSON válido (sintaxis rota).
        # 'KeyError': falta una clave esperada en un dict (datos[campo] falla).
        except (json.JSONDecodeError, KeyError) as e:
            # Si los datos están corruptos, NO hacemos crash.
            # Avisamos al usuario y arrancamos con lista vacía (fail-safe).
            print(f"Advertencia: error al cargar {self.ruta_archivo}: {e}")
            self.clientes = []

    def guardar(self) -> None:
        """
        Guarda la lista actual de clientes al archivo JSON (serialización).

        Se llama AUTOMÁTICAMENTE después de cada operación que modifica
        (crear/actualizar/eliminar). Esto se llama "write-through pattern":
        cada cambio se persiste inmediatamente, no se acumula en memoria.

        Pros: si el programa crashea, los datos están seguros en disco.
        Cons: cada operación toca el disco (lento si hay miles de clientes).
        Para AXANET con cientos de clientes, write-through es perfecto.
        """
        # Convertir cada objeto Cliente a su representación dict.
        # Lo necesitamos porque json.dump() no sabe serializar objetos custom.
        datos = [c.a_dict() for c in self.clientes]

        # 'w' = modo escritura (write). Si el archivo existe, se SOBRESCRIBE.
        # Si no existe, se crea.
        with open(self.ruta_archivo, 'w', encoding='utf-8') as f:
            # json.dump() escribe el diccionario al archivo en formato JSON.
            #
            # ensure_ascii=False:
            #   - True (default): convierte 'José' → 'Jos\\u00e9' (ilegible).
            #   - False: preserva 'José' tal cual. Mejor para humanos y BDs modernas.
            #
            # indent=2:
            #   - Sin indent: una línea gigante {"id":"1","nombre":"Juan","..."}.
            #   - indent=2: archivo bonito con saltos de línea e indentación.
            #   - 2 espacios es el estándar; 4 también se ve común.
            json.dump(datos, f, ensure_ascii=False, indent=2)

    # ========================================================================
    # CREATE — Operación 1 de CRUD
    # ========================================================================
    def crear(self, nombre: str, correo: str, telefono: str,
              direccion: str) -> Cliente:
        """
        CREATE: crea y agrega un nuevo cliente.

        Args:
            nombre, correo, telefono, direccion: datos del cliente.

        Returns:
            El cliente recién creado (útil para que el llamador vea el ID).

        Raises:
            ValueError: si los datos no son válidos (validación en Cliente).
                       El gestor NO captura este error; lo propaga al llamador.
        """
        # Cliente(...) llama a __init__ que valida y lanza ValueError si algo está mal.
        # Si llega a la siguiente línea, los datos son válidos.
        cliente = Cliente(nombre, correo, telefono, direccion)

        # .append() agrega al final de la lista (in-place, sin retornar nada nuevo).
        self.clientes.append(cliente)

        # Persistir inmediatamente (write-through).
        self.guardar()

        return cliente

    # ========================================================================
    # READ — Operaciones 2 de CRUD (puede tener varias)
    # ========================================================================
    def obtener_por_id(self, cliente_id: str) -> Optional[Cliente]:
        """
        READ: busca un cliente por su ID.

        Optional[Cliente] significa: "puede retornar un Cliente, o puede
        retornar None". Es la forma moderna de manejar "no encontrado".

        Args:
            cliente_id: ID a buscar.

        Returns:
            El Cliente si existe, None si no.
        """
        # Iteramos sobre todos los clientes hasta encontrar uno con ese ID.
        # Patrón "linear search" — O(n) en complejidad.
        # Si tuviéramos miles de clientes, usaríamos un dict para O(1).
        for cliente in self.clientes:
            if cliente.id == cliente_id:
                return cliente  # Encontrado, retornar e interrumpir el for

        # Si terminamos el for sin encontrar, retornamos None.
        # Retornar None es mejor que lanzar excepción aquí: "no encontrado"
        # no es un error, es una respuesta válida.
        return None

    def listar_todos(self) -> List[Cliente]:
        """
        READ: lista todos los clientes.

        Returns:
            Lista (COPIA) de todos los clientes.
        """
        # .copy() crea una nueva lista con los mismos elementos.
        # ¿Por qué copia y no la original?
        # PROGRAMACIÓN DEFENSIVA: si retornáramos self.clientes directamente,
        # alguien podría hacer:
        #     lista = gestor.listar_todos()
        #     lista.clear()
        # Y borraría todos los clientes de la memoria del gestor SIN llamar a
        # eliminar(). Con .copy(), el usuario solo modifica su copia.
        return self.clientes.copy()

    # ========================================================================
    # UPDATE — Operación 3 de CRUD
    # ========================================================================
    def actualizar(self, cliente_id: str, datos: Dict[str, Any]) -> Optional[Cliente]:
        """
        UPDATE: modifica los campos especificados de un cliente.

        Args:
            cliente_id: ID del cliente a modificar.
            datos: dict con campos a cambiar. Solo los campos que están
                  en el dict se modifican; los demás permanecen iguales.
                  Ej: {"nombre": "Juan Nuevo"} solo cambia el nombre.

        Returns:
            El cliente actualizado, o None si no se encontró.

        Raises:
            ValueError: si los datos nuevos no son válidos (al re-validar).
        """
        # Reusamos el método obtener_por_id() (DRY: Don't Repeat Yourself).
        cliente = self.obtener_por_id(cliente_id)

        # Si no existe, retornamos None (igual que obtener_por_id).
        # No lanzamos error: "no encontrado" es respuesta válida.
        if not cliente:
            return None

        # Aplicar solo los campos que se quieren cambiar.
        # El patrón "if X in datos" permite actualizaciones PARCIALES:
        # el usuario puede actualizar solo el correo sin tocar los demás.
        if "nombre" in datos:
            cliente.nombre = datos["nombre"]
        if "correo" in datos:
            cliente.correo = datos["correo"]
        if "telefono" in datos:
            cliente.telefono = datos["telefono"]
        if "direccion" in datos:
            cliente.direccion = datos["direccion"]

        # Re-validar después de los cambios.
        # CRÍTICO: sin esto, alguien podría cambiar 'telefono' a "abc" y la
        # validación original de __init__ no atraparía el problema.
        # Si validar() lanza ValueError, el cliente queda en estado inválido en
        # memoria pero NO se guarda al archivo. En producción usaríamos
        # transacciones para hacer esto perfectamente atómico.
        cliente.validar()

        # Persistir cambios al disco.
        self.guardar()

        return cliente

    # ========================================================================
    # DELETE — Operación 4 de CRUD
    # ========================================================================
    def eliminar(self, cliente_id: str) -> bool:
        """
        DELETE: elimina un cliente por ID.

        Args:
            cliente_id: ID del cliente a eliminar.

        Returns:
            True si se eliminó, False si no se encontró.
            (Retornar bool es más útil que None: el usuario sabe si pasó algo)
        """
        cliente = self.obtener_por_id(cliente_id)
        if not cliente:
            return False  # No existía, nada que eliminar

        # .remove() busca y elimina la primera ocurrencia del elemento.
        # Si tuviéramos duplicados (mismo objeto en la lista varias veces),
        # solo eliminaría el primero. Aquí no aplica, pero es bueno saberlo.
        self.clientes.remove(cliente)

        # Persistir el cambio.
        self.guardar()

        return True
