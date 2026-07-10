from __future__ import annotations

import json
import os
import shutil
import uuid
from datetime import datetime
from functools import wraps
from pathlib import Path

from dotenv import load_dotenv
from flask import (
    Flask, abort, flash, redirect, render_template, request,
    send_from_directory, session, url_for
)
from werkzeug.utils import secure_filename

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
CONTENT_FILE = DATA_DIR / "content.json"

ALLOWED_EXTENSIONS = {
    "png", "jpg", "jpeg", "gif", "webp",
    "pdf", "doc", "docx", "ppt", "pptx",
    "xls", "xlsx", "txt", "zip", "py"
}

SECTION_LABELS = {
    "parciales": "Parciales",
    "laboratorios": "Laboratorios",
    "ejercicios": "Ejercicio Práctico",
    "talleres": "Taller Práctico",
    "investigaciones": "Investigación",
}


def default_content() -> dict:
    return {
        "materia": {
            "nombre": "Programación II",
            "universidad": "Universidad Tecnológica de Panamá",
            "profesor": "Napoleón Ibarra",
            "descripcion": (
                "Portafolio académico de la asignatura Programación II. "
                "Aquí se presentan trabajos, laboratorios, parciales, ejercicios "
                "prácticos, talleres e investigaciones."
            )
        },
        "estudiante": {
            "nombre": "Nombre del estudiante",
            "cedula": "",
            "carrera": "Licenciatura en Ciberseguridad",
            "facultad": "Facultad de Ingeniería de Sistemas Computacionales",
            "centro": "Centro Regional de Chiriquí",
            "correo": "",
            "descripcion": (
                "Estudiante interesado en el desarrollo de software, Python "
                "y la ciberseguridad."
            ),
            "foto": "",
            "github": "",
            "linkedin": ""
        },
        "certificaciones": [],
        "habilidades": [
            {"id": uuid.uuid4().hex, "nombre": "Python", "nivel": 85, "descripcion": "Programación, automatización y desarrollo web."},
            {"id": uuid.uuid4().hex, "nombre": "Flask", "nivel": 75, "descripcion": "Creación de aplicaciones web dinámicas."},
            {"id": uuid.uuid4().hex, "nombre": "HTML y CSS", "nivel": 80, "descripcion": "Diseño de interfaces modernas y responsivas."}
        ],
        "expectativas": {
            "inicio": "Aprender a desarrollar aplicaciones completas con Python y fortalecer mi lógica de programación.",
            "logros": "Aplicar Flask, archivos JSON, interfaces modernas y buenas prácticas de desarrollo."
        },
        "galeria": [],
        "secciones": {key: [] for key in SECTION_LABELS},
        "actualizado": datetime.now().isoformat(timespec="seconds")
    }


def ensure_storage() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    if not CONTENT_FILE.exists():
        save_content(default_content())


def load_content() -> dict:
    ensure_storage()
    try:
        with CONTENT_FILE.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (json.JSONDecodeError, OSError):
        data = default_content()
        save_content(data)

    # Ensure expected keys exist
    data.setdefault("materia", default_content()["materia"])
    data.setdefault("estudiante", default_content()["estudiante"])
    data.setdefault("certificaciones", [])
    data.setdefault("habilidades", [])
    data.setdefault("expectativas", {"inicio": "", "logros": ""})
    data.setdefault("galeria", [])
    data.setdefault("secciones", {})
    for key in SECTION_LABELS:
        data["secciones"].setdefault(key, [])
    return data


def save_content(data: dict) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    if CONTENT_FILE.exists():
        backup = CONTENT_FILE.with_name("content.backup.json")
        shutil.copy2(CONTENT_FILE, backup)

    data["actualizado"] = datetime.now().isoformat(timespec="seconds")
    temp = CONTENT_FILE.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    temp.replace(CONTENT_FILE)


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_upload(file_storage) -> str:
    if not file_storage or not file_storage.filename:
        return ""

    original = secure_filename(file_storage.filename)
    if not allowed_file(original):
        raise ValueError("Tipo de archivo no permitido.")

    extension = original.rsplit(".", 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{extension}"
    file_storage.save(UPLOAD_DIR / filename)
    return filename


def remove_upload(filename: str) -> None:
    if not filename:
        return
    safe = Path(filename).name
    path = UPLOAD_DIR / safe
    if path.exists() and path.is_file():
        path.unlink()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("Inicia sesión para acceder al panel administrativo.", "warning")
            return redirect(url_for("admin_login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-change-me")
    app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024
    ensure_storage()

    @app.context_processor
    def inject_globals():
        return {"section_labels": SECTION_LABELS}

    @app.get("/")
    def home():
        return render_template("index.html", content=load_content())

    @app.get("/archivo/<path:filename>")
    def uploaded_file(filename):
        return send_from_directory(UPLOAD_DIR, Path(filename).name, as_attachment=False)

    @app.route("/admin/login", methods=["GET", "POST"])
    def admin_login():
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            expected_user = os.getenv("ADMIN_USERNAME", "admin")
            expected_password = os.getenv("ADMIN_PASSWORD", "admin123")

            if username == expected_user and password == expected_password:
                session["admin_logged_in"] = True
                flash("Sesión iniciada correctamente.", "success")
                return redirect(request.args.get("next") or url_for("admin_dashboard"))

            flash("Usuario o contraseña incorrectos.", "danger")
        return render_template("admin/login.html")

    @app.get("/admin/logout")
    def admin_logout():
        session.clear()
        flash("Sesión cerrada.", "success")
        return redirect(url_for("home"))

    @app.get("/admin")
    @login_required
    def admin_dashboard():
        return render_template("admin/dashboard.html", content=load_content())

    @app.post("/admin/informacion")
    @login_required
    def update_information():
        data = load_content()

        materia_fields = ["nombre", "universidad", "profesor", "descripcion"]
        estudiante_fields = [
            "nombre", "cedula", "carrera", "facultad", "centro",
            "correo", "descripcion", "github", "linkedin"
        ]

        for field in materia_fields:
            data["materia"][field] = request.form.get(f"materia_{field}", "").strip()

        for field in estudiante_fields:
            data["estudiante"][field] = request.form.get(f"estudiante_{field}", "").strip()

        photo = request.files.get("foto")
        if photo and photo.filename:
            try:
                new_photo = save_upload(photo)
                remove_upload(data["estudiante"].get("foto", ""))
                data["estudiante"]["foto"] = new_photo
            except ValueError as exc:
                flash(str(exc), "danger")
                return redirect(url_for("admin_dashboard"))

        save_content(data)
        flash("Información actualizada.", "success")
        return redirect(url_for("admin_dashboard"))

    @app.post("/admin/certificaciones/nueva")
    @login_required
    def add_certification():
        data = load_content()
        title = request.form.get("titulo", "").strip()
        issuer = request.form.get("emisor", "").strip()
        year = request.form.get("anio", "").strip()
        description = request.form.get("descripcion", "").strip()

        if not title:
            flash("El título de la certificación es obligatorio.", "danger")
            return redirect(url_for("admin_dashboard"))

        image_name = ""
        upload = request.files.get("archivo")
        if upload and upload.filename:
            try:
                image_name = save_upload(upload)
            except ValueError as exc:
                flash(str(exc), "danger")
                return redirect(url_for("admin_dashboard"))

        data["certificaciones"].append({
            "id": uuid.uuid4().hex,
            "titulo": title,
            "emisor": issuer,
            "anio": year,
            "descripcion": description,
            "archivo": image_name,
        })
        save_content(data)
        flash("Certificación agregada.", "success")
        return redirect(url_for("admin_dashboard"))

    @app.post("/admin/certificaciones/<item_id>/eliminar")
    @login_required
    def delete_certification(item_id):
        data = load_content()
        for item in data["certificaciones"]:
            if item.get("id") == item_id:
                remove_upload(item.get("archivo", ""))
                data["certificaciones"].remove(item)
                save_content(data)
                flash("Certificación eliminada.", "success")
                break
        return redirect(url_for("admin_dashboard"))

    @app.post("/admin/secciones/<section>/nuevo")
    @login_required
    def add_section_item(section):
        if section not in SECTION_LABELS:
            abort(404)

        data = load_content()
        title = request.form.get("titulo", "").strip()
        description = request.form.get("descripcion", "").strip()
        date = request.form.get("fecha", "").strip()

        if not title:
            flash("El título es obligatorio.", "danger")
            return redirect(url_for("admin_dashboard"))

        filename = ""
        upload = request.files.get("archivo")
        if upload and upload.filename:
            try:
                filename = save_upload(upload)
            except ValueError as exc:
                flash(str(exc), "danger")
                return redirect(url_for("admin_dashboard"))

        data["secciones"][section].append({
            "id": uuid.uuid4().hex,
            "titulo": title,
            "descripcion": description,
            "fecha": date,
            "archivo": filename,
        })
        save_content(data)
        flash(f"Elemento agregado a {SECTION_LABELS[section]}.", "success")
        return redirect(url_for("admin_dashboard") + f"#{section}")

    @app.post("/admin/secciones/<section>/<item_id>/eliminar")
    @login_required
    def delete_section_item(section, item_id):
        if section not in SECTION_LABELS:
            abort(404)

        data = load_content()
        items = data["secciones"][section]
        for item in items:
            if item.get("id") == item_id:
                remove_upload(item.get("archivo", ""))
                items.remove(item)
                save_content(data)
                flash("Elemento eliminado.", "success")
                break
        return redirect(url_for("admin_dashboard") + f"#{section}")

    @app.post("/admin/habilidades/nueva")
    @login_required
    def add_skill():
        data = load_content()
        nombre = request.form.get("nombre", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        try:
            nivel = max(0, min(100, int(request.form.get("nivel", "0"))))
        except ValueError:
            nivel = 0
        if not nombre:
            flash("El nombre de la habilidad es obligatorio.", "danger")
            return redirect(url_for("admin_dashboard"))
        data["habilidades"].append({"id": uuid.uuid4().hex, "nombre": nombre, "nivel": nivel, "descripcion": descripcion})
        save_content(data)
        flash("Habilidad agregada.", "success")
        return redirect(url_for("admin_dashboard") + "#habilidades")

    @app.post("/admin/habilidades/<item_id>/eliminar")
    @login_required
    def delete_skill(item_id):
        data = load_content()
        data["habilidades"] = [x for x in data["habilidades"] if x.get("id") != item_id]
        save_content(data)
        flash("Habilidad eliminada.", "success")
        return redirect(url_for("admin_dashboard") + "#habilidades")

    @app.post("/admin/expectativas")
    @login_required
    def update_expectations():
        data = load_content()
        data["expectativas"]["inicio"] = request.form.get("inicio", "").strip()
        data["expectativas"]["logros"] = request.form.get("logros", "").strip()
        save_content(data)
        flash("Expectativas actualizadas.", "success")
        return redirect(url_for("admin_dashboard") + "#expectativas")

    @app.post("/admin/galeria/nueva")
    @login_required
    def add_gallery_image():
        data = load_content()
        titulo = request.form.get("titulo", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        upload = request.files.get("imagen")
        if not upload or not upload.filename:
            flash("Selecciona una imagen.", "danger")
            return redirect(url_for("admin_dashboard") + "#galeria")
        try:
            filename = save_upload(upload)
        except ValueError as exc:
            flash(str(exc), "danger")
            return redirect(url_for("admin_dashboard") + "#galeria")
        data["galeria"].append({"id": uuid.uuid4().hex, "titulo": titulo or "Imagen académica", "descripcion": descripcion, "archivo": filename})
        save_content(data)
        flash("Imagen agregada a la galería.", "success")
        return redirect(url_for("admin_dashboard") + "#galeria")

    @app.post("/admin/galeria/<item_id>/eliminar")
    @login_required
    def delete_gallery_image(item_id):
        data = load_content()
        for item in list(data["galeria"]):
            if item.get("id") == item_id:
                remove_upload(item.get("archivo", ""))
                data["galeria"].remove(item)
                break
        save_content(data)
        flash("Imagen eliminada.", "success")
        return redirect(url_for("admin_dashboard") + "#galeria")

    @app.errorhandler(413)
    def too_large(_):
        flash("El archivo supera el límite de 25 MB.", "danger")
        return redirect(request.referrer or url_for("admin_dashboard"))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
