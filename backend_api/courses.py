from fastapi import APIRouter, HTTPException
from backend_api.database import connection
from backend_api.models import Course

router = APIRouter()

@router.get("/", response_model=list[Course])
def get_courses():
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM cursos")
        return cursor.fetchall()

@router.get("/{course_id}", response_model=Course)
def get_course(course_id: int):
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM cursos WHERE id = %s", (course_id,))
        result = cursor.fetchone()
        if not result:
            raise HTTPException(status_code=404, detail="Curso no encontrado")
        return result

@router.post("/", response_model=Course, status_code=201)
def create_course(course: Course):
    with connection.cursor() as cursor:
        cursor.execute(
            "INSERT INTO cursos (nombre, descripcion, duracion, disponibilidad) VALUES (%s, %s, %s, %s)",
            (course.nombre, course.descripcion, course.duracion, course.disponibilidad)
        )
        connection.commit()
        course.id = cursor.lastrowid
        return course

@router.put("/{course_id}", response_model=Course)
def update_course(course_id: int, course: Course):
    with connection.cursor() as cursor:
        cursor.execute(
            "UPDATE cursos SET nombre=%s, descripcion=%s, duracion=%s, disponibilidad=%s WHERE id=%s",
            (course.nombre, course.descripcion, course.duracion, course.disponibilidad, course_id)
        )
        connection.commit()
        course.id = course_id
        return course

@router.patch("/{course_id}", response_model=Course)
def patch_course(course_id: int, course: Course):
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM cursos WHERE id=%s", (course_id,))
        existing = cursor.fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Curso no encontrado")

        nombre = course.nombre or existing['nombre']
        descripcion = course.descripcion or existing['descripcion']
        duracion = course.duracion or existing['duracion']
        disponibilidad = course.disponibilidad if course.disponibilidad is not None else existing['disponibilidad']

        cursor.execute(
            "UPDATE cursos SET nombre=%s, descripcion=%s, duracion=%s, disponibilidad=%s WHERE id=%s",
            (nombre, descripcion, duracion, disponibilidad, course_id)
        )
        connection.commit()
        return {**existing, "nombre": nombre, "descripcion": descripcion, "duracion": duracion, "disponibilidad": disponibilidad}

@router.delete("/{course_id}")
def delete_course(course_id: int):
    with connection.cursor() as cursor:
        cursor.execute("DELETE FROM cursos WHERE id = %s", (course_id,))
        connection.commit()
        return {"message": "Curso eliminado"}
