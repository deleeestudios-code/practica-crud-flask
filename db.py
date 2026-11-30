import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "academico",
}


def conectar():
    return mysql.connector.connect(**DB_CONFIG)


def listar_carreras():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    sql = """
        select c.id, c.nombre, c.descripcion, count(e.id) as total_estudiantes
        from carreras c
        left join estudiantes e on c.id = e.carrera_id
        group by c.id, c.nombre, c.descripcion
        order by c.nombre asc;
    """
    cursor.execute(sql)
    datos = cursor.fetchall()
    cursor.close()
    conn.close()
    return datos


def obtener_carrera(carrera_id):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("select id, nombre, descripcion from carreras where id = %s;", (carrera_id,))
    carrera = cursor.fetchone()
    cursor.close()
    conn.close()
    return carrera


def existe_carrera_nombre(nombre, excluir_id=None):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    if excluir_id:
        cursor.execute(
            "select id from carreras where lower(nombre) = lower(%s) and id != %s;",
            (nombre, excluir_id),
        )
    else:
        cursor.execute("select id from carreras where lower(nombre) = lower(%s);", (nombre,))
    existe = cursor.fetchone() is not None
    cursor.close()
    conn.close()
    return existe


def crear_carrera(nombre, descripcion):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "insert into carreras (nombre, descripcion) values (%s, %s);",
            (nombre, descripcion if descripcion else None),
        )
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()


def editar_carrera_db(carrera_id, nombre, descripcion):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "update carreras set nombre = %s, descripcion = %s where id = %s;",
            (nombre, descripcion if descripcion else None, carrera_id),
        )
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()


def contar_estudiantes_en_carrera(carrera_id):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("select count(*) as total from estudiantes where carrera_id = %s;", (carrera_id,))
    fila = cursor.fetchone()
    cursor.close()
    conn.close()
    return fila["total"] if fila else 0


def eliminar_carrera_db(carrera_id):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute("delete from carreras where id = %s;", (carrera_id,))
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()


def estudiantes_de_carrera(carrera_id):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "select id, nombre, apellido, correo from estudiantes where carrera_id = %s order by apellido asc;",
        (carrera_id,),
    )
    datos = cursor.fetchall()
    cursor.close()
    conn.close()
    return datos


def contar_estudiantes(buscar="", carrera_id=None):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    sql = "select count(*) as total from estudiantes e join carreras c on e.carrera_id = c.id where 1=1"
    params = []

    if buscar:
        sql += " and (e.apellido like %s or e.correo like %s)"
        patron = "%" + buscar + "%"
        params.extend([patron, patron])

    if carrera_id:
        sql += " and e.carrera_id = %s"
        params.append(carrera_id)

    sql += ";"
    cursor.execute(sql, tuple(params))
    fila = cursor.fetchone()
    cursor.close()
    conn.close()
    return fila["total"] if fila else 0


def listar_estudiantes_paginados(buscar="", carrera_id=None, limite=5, offset=0):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    sql = """
        select e.id, e.nombre, e.apellido, e.correo, e.carrera_id, c.nombre as carrera_nombre
        from estudiantes e
        join carreras c on e.carrera_id = c.id
        where 1=1
    """
    params = []

    if buscar:
        sql += " and (e.apellido like %s or e.correo like %s)"
        patron = "%" + buscar + "%"
        params.extend([patron, patron])

    if carrera_id:
        sql += " and e.carrera_id = %s"
        params.append(carrera_id)

    sql += " order by e.id desc limit %s offset %s;"
    params.extend([limite, offset])

    cursor.execute(sql, tuple(params))
    datos = cursor.fetchall()
    cursor.close()
    conn.close()
    return datos


def obtener_estudiante(estudiante_id):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "select id, nombre, apellido, correo, carrera_id from estudiantes where id = %s;",
        (estudiante_id,),
    )
    est = cursor.fetchone()
    cursor.close()
    conn.close()
    return est


def existe_correo(correo, excluir_id=None):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    if excluir_id:
        cursor.execute(
            "select id from estudiantes where lower(correo) = lower(%s) and id != %s;",
            (correo, excluir_id),
        )
    else:
        cursor.execute("select id from estudiantes where lower(correo) = lower(%s);", (correo,))
    existe = cursor.fetchone() is not None
    cursor.close()
    conn.close()
    return existe


def crear_estudiante_db(nombre, apellido, correo, carrera_id):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "insert into estudiantes (nombre, apellido, correo, carrera_id) values (%s, %s, %s, %s);",
            (nombre, apellido, correo, carrera_id),
        )
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()


def editar_estudiante_db(estudiante_id, nombre, apellido, correo, carrera_id):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "update estudiantes set nombre = %s, apellido = %s, correo = %s, carrera_id = %s where id = %s;",
            (nombre, apellido, correo, carrera_id, estudiante_id),
        )
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()


def eliminar_estudiante_db(estudiante_id):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute("delete from estudiantes where id = %s;", (estudiante_id,))
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()