<!-- ========================================================================
ARCHIVO: README.md
QUÉ HACE: Es la PORTADA del proyecto. Cuando alguien entra a tu repo
          en GitHub, este archivo se muestra automáticamente abajo.
POR QUÉ IMPORTA: Es lo primero que ven posibles contribuyentes,
                reclutadores, profesores. Un buen README los engancha.
                Un README pobre los espanta.

ELEMENTOS QUE TODO BUEN README DEBE TENER:
1. Título y descripción breve
2. Badges de estado (build/tests/coverage)
3. Tecnologías usadas
4. Cómo instalar
5. Cómo usar
6. Cómo correr tests
7. Estructura del proyecto
8. Autor / licencia
========================================================================= -->

# AXANET - Sistema de Gestión de Clientes

<!-- ====================================================================
BADGES: imágenes dinámicas que muestran el estado actual del proyecto.
GitHub Actions genera estas imágenes automáticamente.
Cambian de color: verde si workflow pasa, rojo si falla.
Sirven para que cualquiera vea de un vistazo si el proyecto está sano.

FORMATO: ![texto-alt](URL-de-la-imagen)
URL: https://github.com/USUARIO/REPO/actions/workflows/ARCHIVO.yml/badge.svg
===================================================================== -->
![Testing](https://github.com/TU_USUARIO/axanet-clientes/actions/workflows/testing.yml/badge.svg)
![Lint](https://github.com/TU_USUARIO/axanet-clientes/actions/workflows/lint.yml/badge.svg)
![Deploy](https://github.com/TU_USUARIO/axanet-clientes/actions/workflows/deploy.yml/badge.svg)

Sistema CRUD de clientes desarrollado en Python con persistencia en JSON,
control de versiones con GitFlow y CI/CD automatizado con GitHub Actions.

## Tecnologías

<!-- Lista de tecnologías clave. Útil para que recruiters/profesores
     identifiquen rápidamente qué stack usaste. -->
- Python 3.10+
- pytest para tests
- flake8 para linting
- GitHub Actions para CI/CD
- (Opcional) Docker para containerización

## Instalación

<!-- Bloques de código con ``` y nombre del lenguaje.
     GitHub renderea con sintaxis coloreada automáticamente. -->
\`\`\`bash
# git clone descarga una copia del repo a tu computadora
git clone https://github.com/TU_USUARIO/axanet-clientes.git

# cd entra al directorio recién clonado
cd axanet-clientes

# pip install lee requirements.txt e instala todas las librerías
pip install -r requirements.txt
\`\`\`

## Uso

\`\`\`bash
# Ejecutar la aplicación CLI
# -m indica "ejecutar como módulo"
# src.app apunta al archivo src/app.py
python -m src.app
\`\`\`

## Tests

\`\`\`bash
# Correr todos los tests en la carpeta tests/
# -v = verbose (muestra nombre de cada test)
# --cov=src = mide cobertura de código en src/
pytest tests/ -v --cov=src
\`\`\`

## Estructura del proyecto

<!-- Árbol de directorios. Ayuda a los newcomers a entender la organización. -->
\`\`\`
axanet-clientes/
├── src/
│   ├── __init__.py
│   ├── cliente.py        # Clase Cliente con validaciones
│   ├── gestor.py         # CRUD con persistencia JSON
│   └── app.py            # Menú CLI
├── tests/
│   └── test_cliente.py   # Tests unitarios
├── data/
│   └── clientes.json     # Almacenamiento (gitignored)
├── .github/
│   └── workflows/        # CI/CD
├── requirements.txt
└── README.md
\`\`\`

## GitFlow

<!-- Explicación breve del workflow de Git usado. -->
- `main`: producción estable (solo recibe merges de release)
- `develop`: desarrollo activo (donde se integran features)
- `feature/*`: nuevas funcionalidades (se mergean a develop)

## Autor

[Tu Nombre] — Tecmilenio · Fundamentos de DevOps · 2026
