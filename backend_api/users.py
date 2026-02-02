from fastapi import APIRouter, HTTPException
from backend_api.database import connection
from backend_api.models import User

router = APIRouter()

@router.get("/", response_model=list[User])
def get_users():
    with connection.cursor() as cursor:
        cursor.execute("SELECT id, nombre, apellido, email FROM usuarios")
        return cursor.fetchall()

@router.get("/{user_id}", response_model=User)
def get_user(user_id: int):
    with connection.cursor() as cursor:
        cursor.execute("SELECT id, nombre, apellido, email FROM usuarios WHERE id = %s", (user_id,))
        result = cursor.fetchone()
        if not result:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        return result

@router.post("/", response_model=User, status_code=201)
def create_user(user: User):
    with connection.cursor() as cursor:
        cursor.execute(
            "INSERT INTO usuarios (nombre, apellido, email, contrasena, habilitado) VALUES (%s, %s, %s, %s, %s)",
            (user.nombre, user.apellido, user.email, "1234", True)
        )
        connection.commit()
        user.id = cursor.lastrowid
        return user

@router.put("/{user_id}", response_model=User)
def update_user(user_id: int, user: User):
    with connection.cursor() as cursor:
        cursor.execute(
            "UPDATE usuarios SET nombre=%s, apellido=%s, email=%s WHERE id=%s",
            (user.nombre, user.apellido, user.email, user_id)
        )
        connection.commit()
        user.id = user_id
        return user

@router.patch("/{user_id}", response_model=User)
def patch_user(user_id: int, user: User):
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM usuarios WHERE id=%s", (user_id,))
        existing = cursor.fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")

        nombre = user.nombre or existing['nombre']
        apellido = user.apellido or existing['apellido']
        email = user.email or existing['email']

        cursor.execute(
            "UPDATE usuarios SET nombre=%s, apellido=%s, email=%s WHERE id=%s",
            (nombre, apellido, email, user_id)
        )
        connection.commit()
        return {**existing, "nombre": nombre, "apellido": apellido, "email": email}

@router.delete("/{user_id}")
def delete_user(user_id: int):
    with connection.cursor() as cursor:
        cursor.execute("DELETE FROM usuarios WHERE id = %s", (user_id,))
        connection.commit()
        return {"message": "Usuario eliminado"}
