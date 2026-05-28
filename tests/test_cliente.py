# ============================================================================
# ARCHIVO: tests/test_cliente.py
# QUÉ HACE: Pruebas automatizadas que verifican que el código funciona bien.
# POR QUÉ EXISTEN: Sin tests, no sabes si rompiste algo al hacer cambios.
# Cada test es una pequeña función que ejercita una parte
# del código y verifica que el resultado es el esperado.
# Es la red de seguridad de cualquier proyecto serio.
# CÓMO SE EJECUTAN: pytest los encuentra automáticamente y los corre.
# GitHub Actions los corre en cada push.
# ============================================================================

"""
Tests unitarios para la clase Cliente y el GestorClientes.

Unitarios = prueban UNA unidad pequeña a la vez (una función, una clase).
Diferente a tests de integración (varias unidades juntas) o tests e2e
(la app completa de extremo a extremo).
"""

# 'pytest' es el framework de testing más usado en Python.
# Encuentra automáticamente archivos test_*.py y dentro funciones test_*().
import pytest

# 'tempfile' permite crear archivos temporales que se borran solos.
# Lo usamos para que los tests NO escriban en data/clientes.json real,
# y así no contaminar los datos de la app.
import tempfile

# Importamos las clases que vamos a probar.
from src.cliente import Cliente
from src.gestor import GestorClientes


# ============================================================================
# Tests de la clase Cliente
# ============================================================================
# Cada función que empieza con 'test_' es un test independiente.
# pytest las descubre automáticamente y las corre una por una.

def test_cliente_se_crea_correctamente():
    """
    Test: un Cliente con datos válidos debe crearse sin errores.

    Patrón típico de test:
    1. ARRANGE: preparar los datos de entrada.
    2. ACT: ejecutar la operación que queremos probar.
    3. ASSERT: verificar que el resultado es el esperado.
    """
    # ACT: crear el cliente.
    # Si la validación falla, esto lanzaría ValueError y el test fallaría.
    cliente = Cliente(
        nombre="Juan Pérez",
        correo="juan@ejemplo.com",
        telefono="5551234567",
        direccion="Av. Reforma 100"
    )

    # ASSERT: verificar atributos del cliente creado.
    # 'assert' es una palabra clave de Python:
    # - Si la expresión es True, no pasa nada (test continúa).
    # - Si es False, lanza AssertionError y el test FALLA.
    assert cliente.nombre == "Juan Pérez"
    assert cliente.correo == "juan@ejemplo.com"

    # 'is not None' verifica que existe (que se generó automáticamente).
    # Usamos 'is' (no '!=') porque None es un singleton; es la forma idiomática.
    assert cliente.id is not None  # ID auto-generado


def test_cliente_falla_con_correo_invalido():
    """
    Test NEGATIVO: con un correo malformado, el Cliente debe lanzar ValueError.

    Los tests "happy path" verifican que las cosas FUNCIONAN bien.
    Los tests "negativos" verifican que las cosas FALLAN bien (con error claro).
    Ambos tipos son importantes.
    """
    # 'with pytest.raises(...)' es un context manager:
    # - Si el código adentro NO lanza la excepción esperada, el test FALLA.
    # - Si la lanza, el test PASA (era el comportamiento esperado).
    #
    # 'match="Correo inválido"' verifica también que el MENSAJE de error
    # contenga ese texto. Esto asegura que el error es del correo,
    # no de otro campo.
    with pytest.raises(ValueError, match="Correo inválido"):
        Cliente(
            nombre="Juan",
            correo="no-es-email",  # Falta @ y dominio: malformado a propósito
            telefono="5551234567",
            direccion="Av. Reforma 100"
        )


def test_cliente_falla_con_telefono_invalido():
    """Test negativo: teléfono con menos de 10 dígitos debe fallar."""
    with pytest.raises(ValueError, match="Teléfono"):
        Cliente(
            nombre="Juan",
            correo="juan@ejemplo.com",
            telefono="1234",  # Solo 4 dígitos: falla la regex \d{10}
            direccion="Av. Reforma 100"
        )


def test_cliente_a_dict():
    """
    Test: a_dict() debe retornar un diccionario con todos los campos.

    Esto es importante porque guardar/cargar JSON depende de a_dict().
    Si a_dict() omite un campo, perdemos datos al persistir.
    """
    # Crear cliente con datos mínimos válidos.
    cliente = Cliente("Juan", "j@e.com", "5551234567", "Av. Principal")

    # ACT: convertir a dict.
    d = cliente.a_dict()

    # ASSERT: verificar que el dict tiene la estructura esperada.
    assert d["nombre"] == "Juan"
    assert d["correo"] == "j@e.com"

    # 'in' verifica si una clave existe en el diccionario.
    assert "id" in d
    assert "fecha_creacion" in d


# ============================================================================
# Tests del GestorClientes
# ============================================================================
# Estos tests prueban la PERSISTENCIA, no solo la lógica en memoria.

def test_gestor_crea_y_obtiene():
    """
    Test: el gestor debe poder crear un cliente y luego encontrarlo por ID.

    Esto verifica el flujo Create → Read del CRUD.
    """
    # ARRANGE: archivo temporal único para este test.
    # NamedTemporaryFile crea un archivo con nombre único en /tmp/.
    # suffix=".json" para que el archivo tenga la extensión correcta.
    # delete=False porque queremos controlar nosotros cuándo se borra
    # (con delete=True se borraría al cerrar el 'with', y el gestor lo necesita).
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        ruta = f.name  # .name es la ruta completa del archivo temporal

    # ACT 1: crear el gestor con la ruta temporal.
    # Pasamos la ruta para que NO use data/clientes.json (el real).
    gestor = GestorClientes(ruta_archivo=ruta)

    # ACT 2: crear un cliente.
    cliente = gestor.crear("Juan", "j@e.com", "5551234567", "Av. Principal")

    # ACT 3: buscar el cliente recién creado por su ID.
    encontrado = gestor.obtener_por_id(cliente.id)

    # ASSERT: el cliente fue encontrado y tiene los datos correctos.
    assert encontrado is not None  # Existe
    assert encontrado.nombre == "Juan"  # Es el cliente correcto


def test_gestor_elimina():
    """Test: el gestor debe eliminar correctamente un cliente."""
    # Cada test crea su propio archivo temporal para AISLAMIENTO.
    # Los tests NO deben depender unos de otros. Si test A modifica datos,
    # test B no debería verlos.
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        ruta = f.name

    gestor = GestorClientes(ruta_archivo=ruta)
    cliente = gestor.crear("Juan", "j@e.com", "5551234567", "Av. Principal")

    # ACT: eliminar y verificar que retorna True.
    # 'is True' en vez de '== True' es más estricto: solo pasa si es exactamente True,
    # no si es algo truthy como 1 o "yes".
    assert gestor.eliminar(cliente.id) is True

    # Verificar que ya no se puede encontrar (retorna None).
    assert gestor.obtener_por_id(cliente.id) is None


def test_gestor_eliminar_inexistente():
    """
    Test: eliminar un ID que no existe debe retornar False (no lanzar error).

    Esto verifica el COMPORTAMIENTO esperado en caso de no-encontrado.
    Es importante porque distintos lenguajes manejan esto distinto;
    queremos que nuestro código sea predecible.
    """
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        ruta = f.name

    gestor = GestorClientes(ruta_archivo=ruta)

    # Sin haber creado nada, intentar eliminar un ID inexistente.
    # Debe retornar False, no lanzar excepción.
    assert gestor.eliminar("id-inexistente") is False
