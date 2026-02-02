import pymysql
import os
import hashlib
from dotenv import load_dotenv

load_dotenv()

def connection():
  return pymysql.connect(
      host=os.getenv("MYSQL_HOST"),
      port=int(os.getenv("MYSQL_PORT")),
      user=os.getenv("MYSQL_USER"),
      password=os.getenv("MYSQL_PASSWORD"),
      database=os.getenv("MYSQL_DATABASE"),
      cursorclass=pymysql.cursors.DictCursor
  )

def hash_password(password):
  return hashlib.sha256(password.encode()).hexdigest()

def check_userbymail(email):
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("SELECT * FROM usuarios WHERE email = %s", (email,))
      result = cursor.fetchone()
  conn.close()
  return result

def reg_user(nombre, apellido, email, password, id_rol=3, tipo="user"):
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("""
          INSERT INTO usuarios (id_rol, tipo, nombre, apellido, email, contrasena, habilitado, activo, fecha_creacion, fecha_mod)
          VALUES (%s, %s, %s, %s, %s, %s, 1, 0, NOW(), NOW())
      """, (id_rol, tipo, nombre, apellido, email, hash_password(password)))
      conn.commit()
  conn.close()

def user_addlogin(user_id):
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("UPDATE usuarios SET activo = 1 WHERE id = %s", (user_id,))
      conn.commit()
  conn.close()

def reset_activos():
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("UPDATE usuarios SET activo = 0")
      conn.commit()
  conn.close()

def get_users():
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("""
          SELECT u.id, u.nombre, u.apellido, u.email, u.activo, r.nombre as rol_nombre, u.id_rol
          FROM usuarios u
          JOIN usu_rol r ON u.id_rol = r.id
      """)
      result = cursor.fetchall()
  conn.close()
  return result

def get_user_role(user_id):
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("SELECT id_rol FROM usuarios WHERE id = %s", (user_id,))
      result = cursor.fetchone()
  conn.close()
  return result['id_rol'] if result else None

def inscribir_usuario_en_curso(user_id, curso_id):
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("SELECT * FROM inscripciones WHERE id_usuario=%s AND id_curso=%s", (user_id, curso_id))
      existe = cursor.fetchone()
      if not existe:
          cursor.execute("INSERT INTO inscripciones (id_usuario, id_curso) VALUES (%s, %s)", (user_id, curso_id))
          conn.commit()
          return True
      else:
          return False
  conn.close()

def anular_inscripcion(user_id, curso_id):
  conn = connection()
  try:
      with conn.cursor() as cursor:
          cursor.execute("DELETE FROM inscripciones WHERE id_usuario=%s AND id_curso=%s", (user_id, curso_id))
          result = conn.commit()
          return True
  except Exception as e:
      print(f"Error al anular inscripción: {e}")
      return False
  finally:
      conn.close()

def get_curso(curso_id):
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("SELECT * FROM cursos WHERE id = %s", (curso_id,))
      curso = cursor.fetchone()
  conn.close()
  return curso

def get_usuarios_en_curso(curso_id):
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("""
          SELECT u.id, u.nombre, u.apellido, u.email, COALESCE(i.rol, 'Estudiante') as rol
          FROM inscripciones i
          JOIN usuarios u ON u.id = i.id_usuario
          WHERE i.id_curso = %s
      """, (curso_id,))
      results = cursor.fetchall()
  conn.close()
  return results

def get_usuario(user_id):
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("""
          SELECT u.*, r.nombre AS rol
          FROM usuarios u
          JOIN usu_rol r ON u.id_rol = r.id
          WHERE u.id = %s
      """, (user_id,))
      user = cursor.fetchone()
  conn.close()
  return user


def get_user_by_id(user_id):
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("""
          SELECT u.*, r.nombre AS rol 
          FROM usuarios u
          JOIN usu_rol r ON u.id_rol = r.id
          WHERE u.id = %s
      """, (user_id,))
      result = cursor.fetchone()
  conn.close()
  return result

def get_user_by_email(email):
  """
  Obtiene un usuario por su email
  """
  conn = connection()
  try:
      with conn.cursor() as cursor:
          cursor.execute("""
              SELECT u.*, r.nombre AS rol 
              FROM usuarios u
              JOIN usu_rol r ON u.id_rol = r.id
              WHERE u.email = %s
          """, (email,))
          result = cursor.fetchone()
      return result
  except Exception as e:
      print(f"Error al obtener usuario por email: {e}")
      return None
  finally:
      conn.close()

def get_cursos_usuario(user_id):
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("""
          SELECT c.id, c.nombre, COALESCE(i.rol, 'Estudiante') as rol_usuario
          FROM cursos c
          JOIN inscripciones i ON i.id_curso = c.id
          WHERE i.id_usuario = %s
      """, (user_id,))
      result = cursor.fetchall()
  conn.close()
  return result

def check_inscripcion(user_id, curso_id):
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("SELECT * FROM inscripciones WHERE id_usuario=%s AND id_curso=%s", (user_id, curso_id))
      result = cursor.fetchone() is not None
  conn.close()
  return result

def get_cursos_inscritos_ids(user_id):
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("SELECT id_curso FROM inscripciones WHERE id_usuario=%s", (user_id,))
      result = [row['id_curso'] for row in cursor.fetchall()]
  conn.close()
  return result

def actualizar_usuario(user_id, nombre, apellido, email):
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("""
          UPDATE usuarios SET nombre=%s, apellido=%s, email=%s, fecha_mod=NOW()
          WHERE id=%s
      """, (nombre, apellido, email, user_id))
      conn.commit()
  conn.close()

def get_profesores():
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("""
          SELECT id, nombre, apellido, email 
          FROM usuarios 
          WHERE id_rol = 2
      """)
      result = cursor.fetchall()
  conn.close()
  return result

def asignar_profesor_curso(profesor_id, curso_id, rol="Profesor"):
  conn = connection()
  try:
      with conn.cursor() as cursor:
          # Verificar si ya existe la asignación
          cursor.execute("SELECT * FROM inscripciones WHERE id_usuario=%s AND id_curso=%s", (profesor_id, curso_id))
          existe = cursor.fetchone()
          
          if not existe:
              # Crear la asignación
              cursor.execute("""
                  INSERT INTO inscripciones (id_usuario, id_curso, rol) 
                  VALUES (%s, %s, %s)
              """, (profesor_id, curso_id, rol))
              conn.commit()
              return True
          else:
              # Actualizar el rol si ya existe
              cursor.execute("""
                  UPDATE inscripciones SET rol=%s 
                  WHERE id_usuario=%s AND id_curso=%s
              """, (rol, profesor_id, curso_id))
              conn.commit()
              return True
  except Exception as e:
      print(f"Error al asignar profesor: {e}")
      return False
  finally:
      conn.close()

def crear_profesor(nombre, apellido, email, password):
  try:
      # Verificar si el usuario ya existe
      usuario = check_userbymail(email)
      if usuario:
          # Si existe pero no es profesor, actualizar su rol
          if usuario['id_rol'] != 2:
              conn = connection()
              with conn.cursor() as cursor:
                  cursor.execute("""
                      UPDATE usuarios SET id_rol=2, tipo='admin', fecha_mod=NOW()
                      WHERE id=%s
                  """, (usuario['id'],))
                  conn.commit()
              conn.close()
              return usuario['id']
          return usuario['id']
      else:
          # Crear nuevo usuario con rol de profesor
          conn = connection()
          with conn.cursor() as cursor:
              cursor.execute("""
                  INSERT INTO usuarios (id_rol, tipo, nombre, apellido, email, contrasena, habilitado, activo, fecha_creacion, fecha_mod)
                  VALUES (2, 'admin', %s, %s, %s, %s, 1, 0, NOW(), NOW())
              """, (nombre, apellido, email, hash_password(password)))
              conn.commit()
              # Obtener el ID del nuevo profesor
              cursor.execute("SELECT LAST_INSERT_ID() as id")
              result = cursor.fetchone()
          conn.close()
          return result['id']
  except Exception as e:
      print(f"Error al crear profesor: {e}")
      return None

def get_all_cursos():
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("SELECT * FROM cursos")
      result = cursor.fetchall()
  conn.close()
  return result

def get_profesores_curso(curso_id):
  conn = connection()
  with conn.cursor() as cursor:
      cursor.execute("""
          SELECT u.id, u.nombre, u.apellido, u.email, i.rol
          FROM inscripciones i
          JOIN usuarios u ON u.id = i.id_usuario
          WHERE i.id_curso = %s AND u.id_rol = 2
      """, (curso_id,))
      result = cursor.fetchall()
  conn.close()
  return result

# Nuevas funciones para el sistema de logs

def registrar_log(tipo, usuario, mensaje, ip=None):
  """
  Registra un log en el sistema
  tipo: 'error', 'warning', 'info'
  usuario: nombre o identificador del usuario que realiza la acción
  mensaje: descripción de la acción
  ip: dirección IP desde donde se realiza la acción (opcional)
  """
  conn = connection()
  try:
      with conn.cursor() as cursor:
          cursor.execute("""
              INSERT INTO system_logs (fecha, tipo, usuario, mensaje, ip)
              VALUES (NOW(), %s, %s, %s, %s)
          """, (tipo, usuario, mensaje, ip))
          conn.commit()
  except Exception as e:
      print(f"Error al registrar log: {e}")
  finally:
      conn.close()

def get_system_logs(limit=100):
  """
  Obtiene los logs del sistema
  limit: cantidad máxima de logs a obtener
  """
  conn = connection()
  try:
      with conn.cursor() as cursor:
          cursor.execute("""
              SELECT id, fecha, tipo, usuario, mensaje, ip
              FROM system_logs
              ORDER BY fecha DESC
              LIMIT %s
          """, (limit,))
          result = cursor.fetchall()
      return result
  except Exception as e:
      print(f"Error al obtener logs: {e}")
      return []
  finally:
      conn.close()

def get_total_usuarios():
  """
  Obtiene el total de usuarios registrados
  """
  conn = connection()
  try:
      with conn.cursor() as cursor:
          cursor.execute("SELECT COUNT(*) as total FROM usuarios")
          result = cursor.fetchone()
      return result['total'] if result else 0
  finally:
      conn.close()

def get_total_cursos():
  """
  Obtiene el total de cursos disponibles
  """
  conn = connection()
  try:
      with conn.cursor() as cursor:
          cursor.execute("SELECT COUNT(*) as total FROM cursos")
          result = cursor.fetchone()
      return result['total'] if result else 0
  finally:
      conn.close()

def get_total_inscripciones():
  """
  Obtiene el total de inscripciones
  """
  conn = connection()
  try:
      with conn.cursor() as cursor:
          cursor.execute("SELECT COUNT(*) as total FROM inscripciones")
          result = cursor.fetchone()
      return result['total'] if result else 0
  finally:
      conn.close()

def cambiar_rol_usuario(user_id, nuevo_rol):
  """
  Cambia el rol de un usuario
  """
  conn = connection()
  try:
      with conn.cursor() as cursor:
          cursor.execute("""
              UPDATE usuarios SET id_rol=%s, fecha_mod=NOW()
              WHERE id=%s
          """, (nuevo_rol, user_id))
          conn.commit()
          return True
  except Exception as e:
      print(f"Error al cambiar rol de usuario: {e}")
      return False
  finally:
      conn.close()

def eliminar_usuario(user_id):
  """
  Elimina un usuario del sistema
  """
  conn = connection()
  try:
      with conn.cursor() as cursor:
          # Primero eliminar las inscripciones del usuario
          cursor.execute("DELETE FROM inscripciones WHERE id_usuario=%s", (user_id,))
          # Luego eliminar el usuario
          cursor.execute("DELETE FROM usuarios WHERE id=%s", (user_id,))
          conn.commit()
          return True
  except Exception as e:
      print(f"Error al eliminar usuario: {e}")
      return False
  finally:
      conn.close()

def get_cursos_usuario_count(user_id):
  """
  Obtiene el número de cursos en los que está inscrito un usuario
  """
  conn = connection()
  try:
      with conn.cursor() as cursor:
          cursor.execute("SELECT COUNT(*) as total FROM inscripciones WHERE id_usuario=%s", (user_id,))
          result = cursor.fetchone()
          return result['total'] if result else 0
  finally:
      conn.close()

def actualizar_imagen_usuario(user_id, imagen_path):
  """
  Actualiza la imagen de perfil de un usuario
  """
  conn = connection()
  try:
      print(f"DEBUG: Actualizando imagen de usuario {user_id} con ruta {imagen_path}")
      with conn.cursor() as cursor:
          cursor.execute("""
              UPDATE usuarios SET imagen=%s, fecha_mod=NOW()
              WHERE id=%s
          """, (imagen_path, user_id))
          # El método commit() no devuelve el número de filas afectadas
          conn.commit()
          print(f"DEBUG: Filas afectadas: {cursor.rowcount}")
          return True
  except Exception as e:
      print(f"Error al actualizar imagen de usuario: {e}")
      return False
  finally:
      conn.close()

def actualizar_imagen_curso(curso_id, imagen_path):
  """
  Actualiza la imagen de un curso
  """
  conn = connection()
  try:
      with conn.cursor() as cursor:
          cursor.execute("""
              UPDATE cursos SET imagen=%s
              WHERE id=%s
          """, (imagen_path, curso_id))
          conn.commit()
          return True
  except Exception as e:
      print(f"Error al actualizar imagen de curso: {e}")
      return False
  finally:
      conn.close()

def get_imagen_usuario(user_id):
  """
  Obtiene la imagen de perfil de un usuario
  """
  conn = connection()
  try:
      with conn.cursor() as cursor:
          cursor.execute("SELECT imagen FROM usuarios WHERE id=%s", (user_id,))
          result = cursor.fetchone()
          return result['imagen'] if result and 'imagen' in result and result['imagen'] else None
  except Exception as e:
      print(f"Error al obtener imagen de usuario: {e}")
      return None
  finally:
      conn.close()

def get_imagen_curso(curso_id):
  """
  Obtiene la imagen de un curso
  """
  conn = connection()
  try:
      with conn.cursor() as cursor:
          cursor.execute("SELECT imagen FROM cursos WHERE id=%s", (curso_id,))
          result = cursor.fetchone()
          return result['imagen'] if result and 'imagen' in result and result['imagen'] else None
  except Exception as e:
      print(f"Error al obtener imagen de curso: {e}")
      return None
  finally:
      conn.close()

def verificar_contrasena(user_id, password):
    """
    Verifica si la contraseña proporcionada coincide con la almacenada para el usuario
    """
    conn = connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT contrasena FROM usuarios WHERE id = %s", (user_id,))
            result = cursor.fetchone()
            if result:
                return result['contrasena'] == hash_password(password)
            return False
    except Exception as e:
        print(f"Error al verificar contraseña: {e}")
        return False
    finally:
        conn.close()

def actualizar_contrasena(user_id, new_password):
    """
    Actualiza la contraseña de un usuario
    """
    conn = connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                UPDATE usuarios SET contrasena = %s, fecha_mod = NOW()
                WHERE id = %s
            """, (hash_password(new_password), user_id))
            conn.commit()
            return True
    except Exception as e:
        print(f"Error al actualizar contraseña: {e}")
        return False
    finally:
        conn.close()