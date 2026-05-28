# ============================================================================
# ARCHIVO: src/cliente.py
# QUÉ HACE: Define la clase Cliente con sus atributos y reglas de validación.
# POR QUÉ EXISTE: Separar el "modelo" (qué es un cliente) del "gestor"
# (cómo se almacenan muchos clientes). Principio de
# responsabilidad única (SRP).
# ============================================================================

"""
Módulo del modelo Cliente para AXANET.

Define la clase Cliente con sus atributos básicos y validación.
Este "docstring" del módulo es lo PRIMERO que ven herramientas como
Sphinx (generador de documentación) o IDEs cuando muestran ayuda.
"""

# ----- IMPORTACIONES -----
# 're' = regular expressions. Para validar correo y teléfono con patrones.
# Lo usamos porque escribir "verificar que tenga @ y un punto" a mano es
# verboso y propenso a errores; una expresión regular lo resuelve en una línea.
import re

# 'uuid' = Universal Unique Identifier. Genera IDs únicos sin necesidad
# de una base de datos. Cada llamada produce un string irrepetible.
# Alternativa más simple sería un contador 1, 2, 3..., pero al fusionar
# datos de varios sistemas habría colisiones; UUID nunca colisiona.
import uuid

# 'datetime' nos da la fecha y hora actuales. Se usa para guardar
# cuándo fue creado cada cliente. Útil para auditoría.
from datetime import datetime

# 'typing' nos permite anotar qué tipo recibe/retorna cada función.
# Dict[str, Any] = "diccionario donde las claves son strings y los valores
# son de cualquier tipo". Esto NO cambia el comportamiento en runtime, pero
# tu IDE te avisa si pasas el tipo incorrecto. Es buena práctica moderna.
from typing import Dict, Any


class Cliente:
    """
    Representa un cliente de AXANET.

    Es una clase "modelo": solo contiene datos y validación.
    NO sabe cómo guardarse a un archivo (eso lo hace GestorClientes).
    NO sabe cómo mostrarse al usuario (eso lo hace app.py).
    Esto se llama "separación de responsabilidades".

    Atributos:
        id (str): Identificador único generado automáticamente (UUID).
        nombre (str): Nombre completo del cliente.
        correo (str): Email del cliente (validado con regex).
        telefono (str): Teléfono del cliente (10 dígitos).
        direccion (str): Dirección postal del cliente.
        fecha_creacion (datetime): Cuándo se creó el cliente.
    """

    def __init__(self, nombre: str, correo: str, telefono: str,
                 direccion: str, id: str = None):
        """
        Constructor: se llama cuando hacemos Cliente(...) en otro archivo.

        Es como una receta: recibe los ingredientes (parámetros) y arma
        el objeto. El parámetro 'self' es OBLIGATORIO en Python y se
        refiere al objeto que se está construyendo (como 'this' en otros
        lenguajes).

        Args:
            nombre: nombre completo del cliente. Ej: "Juan Pérez"
            correo: email válido. Ej: "juan@ejemplo.com"
            telefono: 10 dígitos. Ej: "5551234567"
            direccion: dirección postal. Ej: "Av. Reforma 100"
            id: opcional. Si no se da, se genera UUID automático.
                Lo necesitamos opcional porque al CARGAR clientes desde
                JSON queremos preservar el ID original, no generar uno nuevo.

        Raises:
            ValueError: si algún campo no es válido. El programa que llama
                        debe usar try/except para manejar esto.
        """
        # ----- Generación de ID -----
        # Patrón: "si me dieron un id, úsalo; si no, genera uno nuevo"
        # uuid.uuid4() retorna algo como '550e8400-e29b-41d4-a716-446655440000'
        # str(...) lo convierte a string (uuid retorna un objeto UUID, no string)
        # [:8] toma solo los primeros 8 caracteres para que sea más legible.
        # En producción real usaríamos los 36 caracteres completos para garantizar
        # unicidad, pero 8 caracteres = 4 mil millones de combinaciones, suficiente.
        self.id = id if id else str(uuid.uuid4())[:8]

        # ----- Asignación de atributos -----
        # 'self.algo = X' significa "guarda X como atributo del objeto".
        # Después podemos leer estos atributos desde fuera: cliente.nombre
        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono
        self.direccion = direccion

        # datetime.now() captura el INSTANTE EXACTO en que se crea el objeto.
        # Esto se queda fijo; nunca cambia salvo que lo modifiquemos.
        self.fecha_creacion = datetime.now()

        # ----- Validación al final del constructor -----
        # Patrón "fail-fast": validar lo más temprano posible.
        # Si los datos están mal, lanzamos error INMEDIATAMENTE en vez de
        # esperar a que algún método más adelante reviente con un mensaje confuso.
        # Si validar() lanza ValueError, el objeto NUNCA se termina de construir.
        self.validar()

    def validar(self) -> None:
        """
        Valida que todos los campos sean correctos.

        El '-> None' indica que esta función NO retorna nada útil (solo
        lanza excepción si algo está mal, o termina silenciosamente si todo OK).

        Raises:
            ValueError: con mensaje específico si algo falla.
                       El mensaje debe ser claro para que el usuario
                       sepa QUÉ campo y POR QUÉ está mal.
        """
        # ----- Validación 1: nombre no vacío y mínimo 3 chars -----
        # 'not self.nombre' es True si nombre es None, "" o cualquier valor "falsy"
        # .strip() quita espacios al inicio y final, por si el usuario tipea "   "
        # len(...) < 3 detecta nombres demasiado cortos como "Jo" o "X"
        if not self.nombre or len(self.nombre.strip()) < 3:
            raise ValueError("Nombre debe tener al menos 3 caracteres")

        # ----- Validación 2: correo con regex -----
        # Una expresión regular (regex) es un patrón que describe textos válidos.
        # Desglose del patrón:
        #   ^              = inicio del string
        #   [a-zA-Z0-9._%+-]+   = uno o más caracteres permitidos antes del @
        #                         (letras, números, punto, guion, etc.)
        #   @              = el símbolo @ literal
        #   [a-zA-Z0-9.-]+ = el dominio (letras, números, puntos, guiones)
        #   \.             = un punto literal (con \ porque . tiene significado especial)
        #   [a-zA-Z]{2,}   = la extensión: al menos 2 letras (.com, .mx, .info)
        #   $              = fin del string
        # La 'r' antes del string es "raw string": evita que Python interprete \.
        patron_email = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"

        # re.match() intenta hacer match desde el INICIO del string.
        # Retorna un objeto Match si encuentra, o None si no.
        # 'not re.match(...)' es True cuando NO hubo match.
        if not re.match(patron_email, self.correo):
            # f"..." es f-string: permite incrustar variables con {nombre}
            # Muy útil para mensajes de error que incluyen el valor inválido.
            raise ValueError(f"Correo inválido: {self.correo}")

        # ----- Validación 3: teléfono = exactamente 10 dígitos -----
        # Patrón r"^\d{10}$":
        #   ^       = inicio
        #   \d{10}  = EXACTAMENTE 10 dígitos (0-9). {10} significa "10 veces"
        #   $       = fin
        # Si tiene letras, espacios, guiones o cualquier otra cosa, NO hace match.
        if not re.match(r"^\d{10}$", self.telefono):
            raise ValueError(f"Teléfono debe tener 10 dígitos: {self.telefono}")

        # ----- Validación 4: dirección no vacía y mínimo 5 chars -----
        # Misma lógica que nombre, pero límite más alto porque una dirección
        # corta como "Av X" no es realista; mínimo "Calle X 1" o algo así.
        if not self.direccion or len(self.direccion.strip()) < 5:
            raise ValueError("Dirección debe tener al menos 5 caracteres")

    def a_dict(self) -> Dict[str, Any]:
        """
        Convierte el cliente a diccionario (para guardar en JSON).

        ¿Por qué un diccionario y no el objeto directo?
        - Los archivos JSON solo entienden tipos primitivos: dict, list,
          string, number, bool, null. NO entienden clases Python custom.
        - Para guardar un Cliente en JSON, primero lo "aplanamos" a un dict.

        Returns:
            dict con todos los atributos del cliente, listo para json.dump().
        """
        # Retornamos un diccionario que mapea cada atributo a su valor.
        # El método 'a_dict' es nuestro propio nombre; la convención formal
        # de Python sería '__dict__' o 'to_dict', pero usamos español por
        # consistencia con el resto del código educativo.
        return {
            "id": self.id,
            "nombre": self.nombre,
            "correo": self.correo,
            "telefono": self.telefono,
            "direccion": self.direccion,
            # datetime NO es JSON-serializable directamente.
            # .isoformat() lo convierte a string formato ISO 8601:
            # "2026-05-27T14:30:00.123456" (estándar internacional, parseable)
            "fecha_creacion": self.fecha_creacion.isoformat()
        }

    @classmethod
    def desde_dict(cls, datos: Dict[str, Any]) -> "Cliente":
        """
        Crea un Cliente desde un diccionario (proceso inverso a a_dict).

        El decorador '@classmethod' indica que NO es un método normal:
        - Un método normal recibe 'self' (la instancia ya creada).
        - Un classmethod recibe 'cls' (la CLASE, no una instancia).
        - Lo usamos cuando queremos un constructor alternativo.

        Esto se llama "patrón factory": un método que fabrica objetos.

        ¿Por qué no usar el __init__ directo?
        - Podríamos hacer Cliente(**datos) en su lugar, pero entonces
          NO podríamos preservar el ID original ni la fecha_creacion.
        - desde_dict nos da control total sobre cómo reconstruir el objeto.

        Args:
            datos: diccionario con los campos del cliente (el que retornó a_dict).

        Returns:
            Una nueva instancia de Cliente con los datos preservados.
        """
        # Creamos el cliente usando el constructor normal.
        # 'cls' es Cliente (la clase). cls(...) es lo mismo que Cliente(...)
        # pero más flexible si alguien hereda de Cliente.
        # .get("id") retorna None si "id" no está en el dict (no lanza error).
        cliente = cls(
            nombre=datos["nombre"],
            correo=datos["correo"],
            telefono=datos["telefono"],
            direccion=datos["direccion"],
            id=datos.get("id")
        )

        # Preservar fecha original si viene en los datos.
        # Sin esto, cada vez que cargamos un cliente de JSON, su fecha_creacion
        # sería "ahora", borrando la fecha real. Eso destruye la auditoría.
        if "fecha_creacion" in datos:
            # fromisoformat() es lo inverso de isoformat(): string → datetime
            cliente.fecha_creacion = datetime.fromisoformat(datos["fecha_creacion"])

        return cliente

    def __str__(self) -> str:
        """
        Define cómo se ve el objeto cuando hacemos print(cliente).

        Sin este método, print(cliente) mostraría algo feo como:
        <__main__.Cliente object at 0x10abc1234>

        Con este método, muestra algo legible: Cliente(a1b2c3, Juan, juan@e.com)

        Los métodos con doble underscore (__nombre__) se llaman "dunder methods"
        o "magic methods". Python los llama automáticamente en situaciones específicas.
        """
        return f"Cliente({self.id}, {self.nombre}, {self.correo})"

    def __eq__(self, other) -> bool:
        """
        Define qué significa "==" entre dos Clientes.
        Sin este método, Python compara por IDENTIDAD (mismo objeto en memoria).
        Con este método, comparamos por VALOR (mismo ID lógico).
        Cuándo se ejecuta automáticamente:
            cliente1 == cliente2      # llama a cliente1.__eq__(cliente2)
            cliente in lista_clientes # usa __eq__ internamente
        Args:
            other: cualquier objeto. Python no garantiza el tipo.
        Returns:
            True si ambos son Cliente con el mismo ID, False si no.
        """
        # GUARD CLAUSE: si 'other' NO es un Cliente, no son iguales.
        # isinstance() verifica el tipo. Sin este check, comparar Cliente == "Juan"
        # daría error porque "Juan" no tiene atributo .id.
        if not isinstance(other, Cliente):
            return False
        # Comparamos solo por ID (no por todos los atributos).
        # ¿Por qué? Porque el ID es lo que define IDENTIDAD.
        # Dos clientes con el mismo ID son el mismo cliente lógicamente,
        # aunque otros atributos estén desactualizados en una copia.
        return self.id == other.id
    
    def __repr__(self) -> str:
        """
        Define la representación TÉCNICA del objeto (para debugging).
        Diferencia con __str__:
        - __str__ es para HUMANOS (legible, amigable).
        - __repr__ es para DEVELOPERS (técnico, idealmente "eval-able").
        Cuándo se ejecuta automáticamente:
            cliente               # en REPL, Python llama __repr__
            print([cliente])      # en listas, también __repr__
            repr(cliente)         # explícitamente
        Convención:
        - Ideal: el output debería poder pegarse en código para recrear el objeto.
        - Aquí: Cliente(id='a1b2c3', nombre='Juan')
        El !r en f-string llama a repr() del valor.
        Sin !r: Cliente(id=a1b2c3, ...) — el id parece variable, no string.
        Con !r: Cliente(id='a1b2c3', ...) — claramente un string.
        """
        return f"Cliente(id={self.id!r}, nombre={self.nombre!r})"
