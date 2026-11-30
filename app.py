import math
from flask import Flask, abort, flash, redirect, render_template, request, url_for
import db

app = Flask(__name__)
app.secret_key = "secreto123"

POR_PAGINA = 5


def correo_valido(correo):
    if "@" not in correo or "." not in correo:
        return False
    partes = correo.split("@")
    if len(partes) != 2 or not partes[0] or not partes[1]:
        return False
    if "." not in partes[1]:
        return False
    return True


@app.route("/")
def inicio():
    return redirect(url_for("listar_carreras"))


@app.route("/carreras", methods=["GET"])
def listar_carreras():
    carreras = db.listar_carreras()
    return render_template("carreras/lista.html", carreras=carreras)


@app.route("/carreras/nueva", methods=["GET", "POST"])
def crear_carrera():
    datos = {"nombre": "", "descripcion": ""}

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        datos = {"nombre": nombre, "descripcion": descripcion}

        error = False
        if not nombre or len(nombre) > 100:
            flash("El nombre es obligatorio y debe tener máximo 100 caracteres.", "danger")
            error = True
        elif db.existe_carrera_nombre(nombre):
            flash("Ese nombre de carrera ya existe.", "danger")
            error = True

        if not descripcion or len(descripcion) > 255:
            flash("La descripción es obligatoria y debe tener máximo 255 caracteres.", "danger")
            error = True

        if error:
            return render_template("carreras/form.html", modo="crear", carrera=datos)

        if db.crear_carrera(nombre, descripcion):
            flash("Carrera creada correctamente.", "success")
            return redirect(url_for("listar_carreras"))

        flash("No se pudo crear la carrera.", "danger")

    return render_template("carreras/form.html", modo="crear", carrera=datos)


@app.route("/carreras/<int:id>/editar", methods=["GET", "POST"])
def editar_carrera(id):
    carrera = db.obtener_carrera(id)
    if not carrera:
        abort(404)

    datos = {
        "id": carrera["id"],
        "nombre": carrera["nombre"],
        "descripcion": carrera["descripcion"] or "",
    }

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        datos = {"id": id, "nombre": nombre, "descripcion": descripcion}

        error = False
        if not nombre or len(nombre) > 100:
            flash("El nombre es obligatorio y debe tener máximo 100 caracteres.", "danger")
            error = True
        elif db.existe_carrera_nombre(nombre, excluir_id=id):
            flash("Ese nombre de carrera ya existe.", "danger")
            error = True

        if not descripcion or len(descripcion) > 255:
            flash("La descripción es obligatoria y debe tener máximo 255 caracteres.", "danger")
            error = True

        if error:
            return render_template("carreras/form.html", modo="editar", carrera=datos)

        if db.editar_carrera_db(id, nombre, descripcion):
            flash("Carrera actualizada correctamente.", "success")
            return redirect(url_for("listar_carreras"))

        flash("No se pudo actualizar la carrera.", "danger")

    return render_template("carreras/form.html", modo="editar", carrera=datos)


@app.route("/carreras/<int:id>/eliminar", methods=["POST"])
def eliminar_carrera(id):
    carrera = db.obtener_carrera(id)
    if not carrera:
        abort(404)

    total = db.contar_estudiantes_en_carrera(id)
    if total > 0:
        flash(f"No se puede eliminar '{carrera['nombre']}' porque tiene {total} estudiante(s).", "warning")
        return redirect(url_for("listar_carreras"))

    if db.eliminar_carrera_db(id):
        flash("Carrera eliminada correctamente.", "success")
    else:
        flash("Error al eliminar la carrera.", "danger")

    return redirect(url_for("listar_carreras"))


@app.route("/carreras/<int:id>", methods=["GET"])
def detalle_carrera(id):
    carrera = db.obtener_carrera(id)
    if not carrera:
        abort(404)

    estudiantes = db.estudiantes_de_carrera(id)
    return render_template("carreras/detalle.html", carrera=carrera, estudiantes=estudiantes)


@app.route("/estudiantes", methods=["GET"])
def listar_estudiantes():
    buscar = request.args.get("buscar", "").strip()
    carrera_texto = request.args.get("carrera_id", "").strip()
    pagina_texto = request.args.get("pagina", "1").strip()

    carrera_id = int(carrera_texto) if carrera_texto.isdigit() else None
    pagina = int(pagina_texto) if pagina_texto.isdigit() and int(pagina_texto) > 0 else 1

    total = db.contar_estudiantes(buscar=buscar, carrera_id=carrera_id)
    total_paginas = max(1, math.ceil(total / POR_PAGINA))
    if pagina > total_paginas:
        pagina = total_paginas

    offset = (pagina - 1) * POR_PAGINA
    estudiantes = db.listar_estudiantes_paginados(
        buscar=buscar,
        carrera_id=carrera_id,
        limite=POR_PAGINA,
        offset=offset,
    )
    carreras = db.listar_carreras()

    return render_template(
        "estudiantes/lista.html",
        estudiantes=estudiantes,
        carreras=carreras,
        buscar=buscar,
        carrera_id=carrera_id,
        pagina=pagina,
        total_paginas=total_paginas,
    )


@app.route("/estudiantes/nuevo", methods=["GET", "POST"])
def crear_estudiante():
    carreras = db.listar_carreras()
    datos = {"nombre": "", "apellido": "", "correo": "", "carrera_id": ""}

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        apellido = request.form.get("apellido", "").strip()
        correo = request.form.get("correo", "").strip()
        carrera_texto = request.form.get("carrera_id", "").strip()
        carrera_id = int(carrera_texto) if carrera_texto.isdigit() else None

        datos = {
            "nombre": nombre,
            "apellido": apellido,
            "correo": correo,
            "carrera_id": carrera_id or "",
        }

        error = False
        if not nombre or len(nombre) > 80:
            flash("El nombre es obligatorio y máximo 80 caracteres.", "danger")
            error = True
        if not apellido or len(apellido) > 80:
            flash("El apellido es obligatorio y máximo 80 caracteres.", "danger")
            error = True
        if not correo or len(correo) > 120:
            flash("El correo es obligatorio y máximo 120 caracteres.", "danger")
            error = True
        elif not correo_valido(correo):
            flash("El correo no tiene un formato válido.", "danger")
            error = True
        elif db.existe_correo(correo):
            flash("Ese correo ya está registrado.", "danger")
            error = True

        if not carrera_id or not db.obtener_carrera(carrera_id):
            flash("Seleccione una carrera válida.", "danger")
            error = True

        if error:
            return render_template("estudiantes/form.html", modo="crear", estudiante=datos, carreras=carreras)

        if db.crear_estudiante_db(nombre, apellido, correo, carrera_id):
            flash("Estudiante creado correctamente.", "success")
            return redirect(url_for("listar_estudiantes"))

        flash("No se pudo crear el estudiante.", "danger")

    return render_template("estudiantes/form.html", modo="crear", estudiante=datos, carreras=carreras)


@app.route("/estudiantes/<int:id>/editar", methods=["GET", "POST"])
def editar_estudiante(id):
    est = db.obtener_estudiante(id)
    if not est:
        abort(404)

    carreras = db.listar_carreras()
    datos = {
        "id": est["id"],
        "nombre": est["nombre"],
        "apellido": est["apellido"],
        "correo": est["correo"],
        "carrera_id": est["carrera_id"],
    }

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        apellido = request.form.get("apellido", "").strip()
        correo = request.form.get("correo", "").strip()
        carrera_texto = request.form.get("carrera_id", "").strip()
        carrera_id = int(carrera_texto) if carrera_texto.isdigit() else None

        datos = {
            "id": id,
            "nombre": nombre,
            "apellido": apellido,
            "correo": correo,
            "carrera_id": carrera_id or "",
        }

        error = False
        if not nombre or len(nombre) > 80:
            flash("El nombre es obligatorio y máximo 80 caracteres.", "danger")
            error = True
        if not apellido or len(apellido) > 80:
            flash("El apellido es obligatorio y máximo 80 caracteres.", "danger")
            error = True
        if not correo or len(correo) > 120:
            flash("El correo es obligatorio y máximo 120 caracteres.", "danger")
            error = True
        elif not correo_valido(correo):
            flash("El correo no tiene un formato válido.", "danger")
            error = True
        elif db.existe_correo(correo, excluir_id=id):
            flash("Ese correo ya está registrado.", "danger")
            error = True

        if not carrera_id or not db.obtener_carrera(carrera_id):
            flash("Seleccione una carrera válida.", "danger")
            error = True

        if error:
            return render_template("estudiantes/form.html", modo="editar", estudiante=datos, carreras=carreras)

        if db.editar_estudiante_db(id, nombre, apellido, correo, carrera_id):
            flash("Estudiante actualizado correctamente.", "success")
            return redirect(url_for("listar_estudiantes"))

        flash("No se pudo actualizar el estudiante.", "danger")

    return render_template("estudiantes/form.html", modo="editar", estudiante=datos, carreras=carreras)


@app.route("/estudiantes/<int:id>/eliminar", methods=["POST"])
def eliminar_estudiante(id):
    est = db.obtener_estudiante(id)
    if not est:
        abort(404)

    if db.eliminar_estudiante_db(id):
        flash("Estudiante eliminado correctamente.", "success")
    else:
        flash("Error al eliminar el estudiante.", "danger")

    return redirect(url_for("listar_estudiantes"))


@app.errorhandler(404)
def no_encontrado(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)