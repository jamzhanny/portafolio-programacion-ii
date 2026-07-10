# Portafolio Programación II

Portafolio académico creado con Flask, archivos JSON y almacenamiento local de archivos. No utiliza base de datos.

## Características

- Página pública profesional con temática de Python.
- Panel privado en `/admin`.
- Edición de información de la materia y del estudiante.
- Certificaciones.
- Parciales, laboratorios, ejercicio práctico, taller práctico e investigación.
- Subida de imágenes, PDF, documentos y otros archivos.
- Persistencia en `data/content.json`.
- Compatible con Windows y GitHub.

## Instalación en Windows PowerShell

```powershell
cd "C:\ruta\del\proyecto"
py -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
python app.py
```

Abre:

- Portafolio: `http://127.0.0.1:5000`
- Administración: `http://127.0.0.1:5000/admin`

## Credenciales

Configúralas en `.env`:

```env
SECRET_KEY=una-clave-larga-y-secreta
ADMIN_USERNAME=admin
ADMIN_PASSWORD=tu-contrasena
```

No subas el archivo `.env` a GitHub.

## Ejecución rápida

También puedes hacer doble clic en `run.bat`.

## Publicación

El proyecto puede subirse a GitHub. Ten en cuenta que plataformas con almacenamiento efímero pueden borrar archivos subidos desde `/admin` después de un reinicio. Para una entrega académica sencilla, GitHub más ejecución local funciona bien. Para publicación permanente con edición web, conviene usar almacenamiento externo.


## Versión futurista
Incluye partículas interactivas, cursor personalizado, tarjetas 3D, botones magnéticos, contadores animados y estética inspirada en Python.


## Nuevas secciones
- Mis habilidades con porcentajes animados.
- Expectativas del curso y logros.
- Galería académica con visor de imágenes.
- Todo editable desde `/admin`.
