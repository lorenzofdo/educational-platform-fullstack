from flask import Flask, render_template, request, redirect, url_for, make_response, flash
import db
import validate
import os
import requests
import traceback
from werkzeug.utils import secure_filename

template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static')
app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
app.secret_key = os.environ.get('FLASK_SECRET_KEY') or os.urandom(32)  # set FLASK_SECRET_KEY in production

# Configuración para la carga de archivos
UPLOAD_FOLDER = os.path.join(static_dir, 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Asegurar que los directorios de uploads existen
os.makedirs(os.path.join(UPLOAD_FOLDER, 'users'), exist_ok=True)
os.makedirs(os.path.join(UPLOAD_FOLDER, 'courses'), exist_ok=True)

# Función para verificar extensiones permitidas
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Añadir contexto global para todas las plantillas
@app.context_processor
def inject_user_role():
    def get_user_role(user_id):
        return db.get_user_role(user_id)
    return dict(get_user_role=get_user_role)

# Añadir al contexto global para todas las plantillas
@app.context_processor
def inject_image_functions():
    return {
        'get_imagen_usuario': db.get_imagen_usuario,
        'get_imagen_curso': db.get_imagen_curso
    }

# Añadir la función get_user_id_by_email al contexto global después de la función inject_image_functions:
@app.context_processor
def inject_user_functions():
    def get_user_id_by_email(email):
        user = db.get_user_by_email(email)
        return user['id'] if user else None
    return dict(get_user_id_by_email=get_user_id_by_email)

# Ruta de prueba para generar logs de warning
@app.route("/test_warning_log")
def test_warning_log():
    # Registrar un log de advertencia
    db.registrar_log('warning', 'Sistema', 'Este es un log de prueba de tipo WARNING', request.remote_addr)
    return redirect(url_for("super_admin", warning_test=True))

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        passw = request.form.get("passw")

        if validate.check_mail(email) and validate.check_passw(passw):
            user = db.check_userbymail(email)
            if user and db.hash_password(passw) == user["contrasena"]:
                db.user_addlogin(user["id"])
                resp = make_response(redirect(url_for("courses", login_success=True)))
                resp.set_cookie("usu", f"{user['id']}_{user['nombre'][0]}{user['apellido'][0]}", max_age=60*60)
                # Registrar log de inicio de sesión
                db.registrar_log('info', f'{user["nombre"]} {user["apellido"]}', 'Inicio de sesión exitoso', request.remote_addr)
                return resp
            # Registrar intento fallido de inicio de sesión
            db.registrar_log('error', 'Sistema', f'Intento fallido de inicio de sesión: {email}', request.remote_addr)
            return render_template("login.html", rerror=True, rerror_msg="Credenciales incorrectas")
        # Registrar datos inválidos
        db.registrar_log('error', 'Sistema', f'Datos inválidos en inicio de sesión: {email}', request.remote_addr)
        return render_template("login.html", rerror=True, rerror_msg="Datos inválidos")
    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        nombre = request.form.get("nombre")
        apellido = request.form.get("apellido")
        email = request.form.get("email")
        passw = request.form.get("passw")

        # Validaciones simples
        if not all([nombre, apellido, email, passw]):
            db.registrar_log('error', 'Sistema', f'Datos incompletos en registro: {email}', request.remote_addr)
            return render_template("signup.html", rerror=True, rerror_msg="Completa todos los campos.")

        if db.check_userbymail(email):
            db.registrar_log('error', 'Sistema', f'Intento de registro con email existente: {email}', request.remote_addr)
            return render_template("signup.html", rerror=True, rerror_msg="El email ya está registrado")

        # Validar longitud mínima de la contraseña
        if len(passw) < 5:
            db.registrar_log('error', 'Sistema', f'Contraseña demasiado corta en registro: {email}', request.remote_addr)
            return render_template("signup.html", rerror=True, rerror_msg="La contraseña debe tener al menos 5 caracteres")

        # Registro de usuario
        db.reg_user(nombre, apellido, email, passw)
        # Registrar log de registro
        db.registrar_log('info', 'Sistema', f'Nuevo usuario registrado: {nombre} {apellido}, {email}')
        return render_template("signup.html", success=True)

    return render_template("signup.html")


@app.route("/courses")
def courses():
    try:
        response = requests.get("http://localhost:8000/courses")
        cursos = response.json()
    except Exception as e:
        cursos = []
        print(f"Error al cargar cursos desde la API: {e}")
        db.registrar_log('error', 'Sistema', f'Error al cargar cursos desde la API: {e}')

    # Verificar si el usuario está logueado para comprobar inscripciones
    cursos_inscritos = []
    cookie_val = request.cookies.get("usu")
    if cookie_val:
        try:
            user_id = int(cookie_val.split("_")[0])
            cursos_inscritos = db.get_cursos_inscritos_ids(user_id)
        except Exception as e:
            print(f"Error al obtener cursos inscritos: {e}")
            db.registrar_log('error', 'Sistema', f'Error al obtener cursos inscritos: {e}')

    login_success = request.args.get("login_success", False)
    inscription_success = request.args.get("inscription_success", False)
    inscription_cancelled = request.args.get("inscription_cancelled", False)
    
    return render_template(
        "courses.html", 
        results=cursos, 
        cursos_inscritos=cursos_inscritos,
        login_success=login_success,
        inscription_success=inscription_success,
        inscription_cancelled=inscription_cancelled
    )

@app.route("/course/<int:id>")
def course_detail(id):
    try:
        response = requests.get(f"http://localhost:8000/courses/{id}")
        curso = response.json()
    except Exception as e:
        curso = {}
        db.registrar_log('error', 'Sistema', f'Error al cargar detalle del curso {id}: {e}')
    return render_template("course_detail.html", curso=curso)

@app.route("/admin")
def admin_panel():
    cookie_val = request.cookies.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))

    # Verificar el rol del usuario
    user_id = int(cookie_val.split("_")[0])
    user_role = db.get_user_role(user_id)
    
    # Solo permitir acceso a roles 1 (super) y 2 (profesor)
    if user_role not in [1, 2]:
        db.registrar_log('warning', 'Sistema', f'Intento de acceso no autorizado al panel de admin por usuario ID: {user_id}')
        return render_template("acceso_denegado.html")

    usuarios = db.get_users()
    profesores = db.get_profesores()
    cursos = db.get_all_cursos()
    
    # Pasar la función get_profesores_curso al contexto de la plantilla
    return render_template(
        "admin_panel.html", 
        users=usuarios, 
        profesores=profesores, 
        cursos=cursos,
        user_role=user_role,
        get_profesores_curso=db.get_profesores_curso
    )

@app.route("/super_admin")
def super_admin():
    cookie_val = request.cookies.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))

    # Verificar el rol del usuario
    user_id = int(cookie_val.split("_")[0])
    user_role = db.get_user_role(user_id)
    
    # Solo permitir acceso a rol 1 (super admin)
    if user_role != 1:
        db.registrar_log('warning', 'Sistema', f'Intento de acceso no autorizado al panel de super admin por usuario ID: {user_id}')
        return render_template("acceso_denegado.html")

    # Obtener datos para el dashboard
    total_usuarios = db.get_total_usuarios()
    total_cursos = db.get_total_cursos()
    total_inscripciones = db.get_total_inscripciones()
    
    # Obtener logs del sistema
    system_logs = db.get_system_logs(100)
    
    # Obtener usuarios para la gestión
    users = db.get_users()
    
    return render_template(
        "super_admin.html",
        total_usuarios=total_usuarios,
        total_cursos=total_cursos,
        total_inscripciones=total_inscripciones,
        system_logs=system_logs,
        users=users,
        get_cursos_usuario=db.get_cursos_usuario,
        get_cursos_usuario_count=db.get_cursos_usuario_count
    )

@app.route("/cambiar_rol_usuario/<int:user_id>", methods=["POST"])
def cambiar_rol_usuario(user_id):
    cookie_val = request.cookies.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))

    # Verificar el rol del usuario
    admin_id = int(cookie_val.split("_")[0])
    admin_role = db.get_user_role(admin_id)
    
    # Solo permitir acceso a rol 1 (super admin)
    if admin_role != 1:
        db.registrar_log('warning', 'Sistema', f'Intento no autorizado de cambiar rol por usuario ID: {admin_id}')
        return render_template("acceso_denegado.html")
    
    nuevo_rol = request.form.get("nuevo_rol")
    if not nuevo_rol:
        db.registrar_log('error', 'Sistema', f'Rol no especificado al intentar cambiar rol de usuario ID: {user_id}')
        return redirect(url_for("super_admin", error=True, error_msg="Rol no especificado"))
    
    success = db.cambiar_rol_usuario(user_id, nuevo_rol)
    if success:
        # Obtener información del usuario para el log
        user = db.get_user_by_id(user_id)
        if user:
            db.registrar_log('info', f'Administrador ID: {admin_id}', f'Cambio de rol para usuario {user["nombre"]} {user["apellido"]} (ID: {user_id}) a rol: {nuevo_rol}')
        return redirect(url_for("super_admin", rol_actualizado=True))
    else:
        db.registrar_log('error', 'Sistema', f'Error al actualizar el rol del usuario ID: {user_id}')
        return redirect(url_for("super_admin", error=True, error_msg="Error al actualizar el rol"))

@app.route("/eliminar_usuario/<int:user_id>", methods=["POST"])
def eliminar_usuario(user_id):
    cookie_val = request.cookies.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))

    # Verificar el rol del usuario
    admin_id = int(cookie_val.split("_")[0])
    admin_role = db.get_user_role(admin_id)
    
    # Solo permitir acceso a rol 1 (super admin)
    if admin_role != 1:
        db.registrar_log('warning', 'Sistema', f'Intento no autorizado de eliminar usuario por usuario ID: {admin_id}')
        return render_template("acceso_denegado.html")
    
    # No permitir eliminar al propio usuario administrador
    if user_id == admin_id:
        db.registrar_log('warning', f'Administrador ID: {admin_id}', 'Intento de eliminar su propio usuario')
        return redirect(url_for("super_admin", error=True, error_msg="No puedes eliminar tu propio usuario"))
    
    # Obtener información del usuario para el log antes de eliminarlo
    user = db.get_user_by_id(user_id)
    
    success = db.eliminar_usuario(user_id)
    if success and user:
        db.registrar_log('info', f'Administrador ID: {admin_id}', f'Usuario eliminado: {user["nombre"]} {user["apellido"]} (ID: {user_id})')
        return redirect(url_for("super_admin", eliminacion_exitosa=True))
    else:
        db.registrar_log('error', 'Sistema', f'Error al eliminar el usuario ID: {user_id}')
        return redirect(url_for("super_admin", error=True, error_msg="Error al eliminar el usuario"))

@app.route("/inscribirse/<int:curso_id>", methods=["POST"])
def inscribirse(curso_id):
    cookie_val = request.cookies.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))  # solo usuarios logueados

    try:
        user_id = int(cookie_val.split("_")[0])
        
        # Verificar si el curso está disponible
        curso = db.get_curso(curso_id)
        if not curso or not curso.get("disponibilidad"):
            db.registrar_log('warning', f'Usuario ID: {user_id}', f'Intento de inscripción en curso no disponible ID: {curso_id}')
            return redirect(url_for("courses", curso_no_disponible=True))
        
        # Verificar si ya está inscrito
        if db.check_inscripcion(user_id, curso_id):
            db.registrar_log('warning', f'Usuario ID: {user_id}', f'Intento de inscripción duplicada en curso ID: {curso_id}')
            return redirect(url_for("courses", error=True, error_msg="Ya estás inscrito en este curso"))
            
        # Inscribir al usuario
        success = db.inscribir_usuario_en_curso(user_id, curso_id)
        if success:
            # Obtener información del usuario y curso para el log
            user = db.get_user_by_id(user_id)
            if user and curso:
                db.registrar_log('info', f'{user["nombre"]} {user["apellido"]}', f'Inscripción en curso: {curso["nombre"]}')
            return redirect(url_for("courses", inscription_success=True))
        else:
            db.registrar_log('error', f'Usuario ID: {user_id}', f'Error al inscribirse en curso ID: {curso_id}')
            return redirect(url_for("courses", error=True, error_msg="Ya estás inscrito en este curso"))
    except Exception as e:
        print(f"Error inscribiendo: {e}")
        db.registrar_log('error', 'Sistema', f'Error al inscribir usuario en curso: {e}')
        return redirect(url_for("courses", error=True, error_msg="Error al inscribirse al curso"))

@app.route("/anular_inscripcion/<int:curso_id>", methods=["POST"])
def anular_inscripcion(curso_id):
    cookie_val = request.cookies.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))  # solo usuarios logueados

    try:
        user_id = int(cookie_val.split("_")[0])
        # Obtener información del usuario y curso para el log antes de eliminar
        user = db.get_user_by_id(user_id)
        curso = db.get_curso(curso_id)
        
        success = db.anular_inscripcion(user_id, curso_id)
        if success and user and curso:
            db.registrar_log('info', f'{user["nombre"]} {user["apellido"]}', f'Anulación de inscripción en curso: {curso["nombre"]}')
            return redirect(url_for("perfil", inscription_cancelled=True))
        else:
            db.registrar_log('error', f'Usuario ID: {user_id}', f'Error al anular inscripción en curso ID: {curso_id}')
            return redirect(url_for("perfil", error=True, error_msg="Error al anular la inscripción"))
    except Exception as e:
        print(f"Error anulando inscripción: {e}")
        db.registrar_log('error', 'Sistema', f'Error al anular inscripción: {e}')
        return redirect(url_for("perfil", error=True, error_msg="Error al anular la inscripción"))


@app.route("/curso/<int:id>/usuarios")
def usuarios_en_curso(id):
    curso = db.get_curso(id)
    usuarios = db.get_usuarios_en_curso(id)
    return render_template("usuarios_en_curso.html", curso=curso, usuarios=usuarios)


@app.route("/logout")
def logout():
    cookie_val = request.cookies.get("usu")
    if cookie_val:
        try:
            user_id = int(cookie_val.split("_")[0])
            user = db.get_user_by_id(user_id)
            if user:
                db.registrar_log('info', f'{user["nombre"]} {user["apellido"]}', 'Cierre de sesión', request.remote_addr)
        except Exception as e:
            print(f"Error al registrar logout: {e}")
            db.registrar_log('error', 'Sistema', f'Error al registrar cierre de sesión: {e}')
    
    resp = make_response(redirect(url_for("home")))
    resp.delete_cookie("usu")
    return resp


@app.route("/crear_curso", methods=["POST"])
def crear_curso():
    cookie_val = request.cookies.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))
        
    # Verificar el rol del usuario
    user_id = int(cookie_val.split("_")[0])
    user_role = db.get_user_role(user_id)
    
    # Solo permitir a roles 1 y 2
    if user_role not in [1, 2]:
        db.registrar_log('warning', f'Usuario ID: {user_id}', 'Intento no autorizado de crear curso')
        return render_template("acceso_denegado.html")
        
    data = {
        "nombre": request.form.get("nombre"),
        "descripcion": request.form.get("descripcion"),
        "duracion": request.form.get("duracion"),
        "disponibilidad": bool(request.form.get("disponibilidad"))
    }
    try:
        requests.post("http://localhost:8000/courses", json=data)
        # Registrar la creación del curso
        user = db.get_user_by_id(user_id)
        if user:
            db.registrar_log('info', f'{user["nombre"]} {user["apellido"]}', f'Curso creado: {data["nombre"]}')
    except Exception as e:
        print("Error al crear curso:", e)
        db.registrar_log('error', 'Sistema', f'Error al crear curso: {e}')
    return redirect(url_for("admin_panel"))

@app.route("/perfil")
def perfil():
    cookie_val = request.cookies.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))

    user_id = int(cookie_val.split("_")[0])
    user = db.get_user_by_id(user_id)
    cursos = db.get_cursos_usuario(user_id)
    
    profile_updated = request.args.get("profile_updated", False)
    inscription_cancelled = request.args.get("inscription_cancelled", False)
    password_updated = request.args.get("password_updated", False)
    error = request.args.get("error", False)
    error_msg = request.args.get("error_msg", "")
    
    return render_template(
        "perfil.html", 
        user=user, 
        cursos=cursos, 
        profile_updated=profile_updated,
        inscription_cancelled=inscription_cancelled,
        password_updated=password_updated,
        error=error,
        error_msg=error_msg
    )

@app.route("/editar_perfil", methods=["POST"])
def editar_perfil():
    cookie_val = request.cookies.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))

    user_id = int(cookie_val.split("_")[0])
    nombre = request.form.get("nombre")
    apellido = request.form.get("apellido")
    email = request.form.get("email")

    try:
        # Actualizar datos básicos
        db.actualizar_usuario(user_id, nombre, apellido, email)
        
        # Procesar imagen si se ha subido
        if 'imagen_perfil' in request.files:
            file = request.files['imagen_perfil']
            if file and file.filename and allowed_file(file.filename):
                try:
                    filename = secure_filename(f"user_{user_id}_{file.filename}")
                    
                    # Asegurar que el directorio existe
                    upload_dir = os.path.join(app.config['UPLOAD_FOLDER'], 'users')
                    os.makedirs(upload_dir, exist_ok=True)
                    
                    filepath = os.path.join(upload_dir, filename)
                    
                    # Imprimir información de depuración
                    print(f"DEBUG: Guardando archivo en: {filepath}")
                    print(f"DEBUG: ¿El directorio existe? {os.path.exists(os.path.dirname(filepath))}")
                    
                    # Guardar el archivo
                    file.save(filepath)
                    
                    # Verificar si el archivo se guardó correctamente
                    if os.path.exists(filepath):
                        print(f"DEBUG: Archivo guardado correctamente en: {filepath}")
                        
                        # Guardar ruta relativa en la base de datos
                        db_path = f"uploads/users/{filename}"
                        result = db.actualizar_imagen_usuario(user_id, db_path)
                        print(f"DEBUG: Resultado de actualizar imagen en BD: {result}")
                        
                        db.registrar_log('info', f'{nombre} {apellido}', f'Actualización de imagen de perfil')
                    else:
                        print(f"ERROR: El archivo no se guardó en: {filepath}")
                        db.registrar_log('error', 'Sistema', f'Error al guardar imagen: archivo no encontrado después de guardar')
                except Exception as e:
                    print(f"ERROR al guardar imagen: {e}")
                    import traceback
                    print(traceback.format_exc())
                    db.registrar_log('error', 'Sistema', f'Error al guardar imagen: {str(e)}')
        
        db.registrar_log('info', f'{nombre} {apellido}', f'Actualización de perfil: {email}')
        return redirect(url_for("perfil", profile_updated=True))
    except Exception as e:
        print(f"ERROR actualizando perfil: {e}")
        import traceback
        print(traceback.format_exc())
        db.registrar_log('error', 'Sistema', f'Error al actualizar perfil: {e}')
        return redirect(url_for("perfil", error=True, error_msg=f"Error al actualizar el perfil: {str(e)}"))

@app.route("/cambiar_contrasena", methods=["POST"])
def cambiar_contrasena():
    cookie_val = request.cookies.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))

    user_id = int(cookie_val.split("_")[0])
    current_password = request.form.get("current_password")
    new_password = request.form.get("new_password")
    confirm_password = request.form.get("confirm_password")
    
    # Validar que se proporcionaron todos los campos
    if not all([current_password, new_password, confirm_password]):
        return redirect(url_for("perfil", error=True, error_msg="Todos los campos son obligatorios"))
    
    # Validar que las contraseñas nuevas coinciden
    if new_password != confirm_password:
        return redirect(url_for("perfil", error=True, error_msg="Las contraseñas nuevas no coinciden"))
    
    # Validar longitud mínima de la contraseña (cambiado a 5 caracteres)
    if len(new_password) < 5:
        return redirect(url_for("perfil", error=True, error_msg="La contraseña debe tener al menos 5 caracteres"))
    
    # Verificar la contraseña actual
    if not db.verificar_contrasena(user_id, current_password):
        return redirect(url_for("perfil", error=True, error_msg="La contraseña actual es incorrecta"))
    
    # Actualizar la contraseña
    if db.actualizar_contrasena(user_id, new_password):
        # Registrar el cambio de contraseña en los logs
        user = db.get_user_by_id(user_id)
        if user:
            db.registrar_log('info', f'{user["nombre"]} {user["apellido"]}', 'Cambio de contraseña exitoso', request.remote_addr)
        return redirect(url_for("perfil", password_updated=True))
    else:
        return redirect(url_for("perfil", error=True, error_msg="Error al actualizar la contraseña"))

# Añadir esta nueva ruta para actualizar la imagen de un curso
@app.route("/actualizar_imagen_curso/<int:curso_id>", methods=["POST"])
def actualizar_imagen_curso(curso_id):
    cookie_val = request.cookies.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))
        
    # Verificar el rol del usuario
    user_id = int(cookie_val.split("_")[0])
    user_role = db.get_user_role(user_id)
    
    # Solo permitir a roles 1 y 2
    if user_role not in [1, 2]:
        db.registrar_log('warning', f'Usuario ID: {user_id}', 'Intento no autorizado de actualizar imagen de curso')
        return render_template("acceso_denegado.html")
    
    try:
        # Procesar imagen si se ha subido
        if 'imagen_curso' in request.files:
            file = request.files['imagen_curso']
            if file and file.filename and allowed_file(file.filename):
                try:
                    filename = secure_filename(f"course_{curso_id}_{file.filename}")
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'courses', filename)
                    
                    # Imprimir información de depuración
                    print(f"Guardando archivo en: {filepath}")
                    print(f"¿El directorio existe? {os.path.exists(os.path.dirname(filepath))}")
                    
                    # Guardar el archivo
                    file.save(filepath)
                    
                    # Verificar si el archivo se guardó correctamente
                    if os.path.exists(filepath):
                        print(f"Archivo guardado correctamente en: {filepath}")
                        
                        # Guardar ruta relativa en la base de datos
                        db_path = f"uploads/courses/{filename}"
                        db.actualizar_imagen_curso(curso_id, db_path)
                        
                        curso = db.get_curso(curso_id)
                        if curso:
                            db.registrar_log('info', f'Usuario ID: {user_id}', f'Actualización de imagen del curso: {curso["nombre"]}')
                        
                        return redirect(url_for("admin_panel", curso_updated=True))
                    else:
                        print(f"Error: El archivo no se guardó en: {filepath}")
                        db.registrar_log('error', 'Sistema', f'Error al guardar imagen de curso: archivo no encontrado después de guardar')
                except Exception as e:
                    print(f"Error al guardar imagen de curso: {e}")
                    print(traceback.format_exc())
                    db.registrar_log('error', 'Sistema', f'Error al guardar imagen de curso: {str(e)}')
                    return redirect(url_for("admin_panel", error=True, error_msg=f"Error al guardar imagen: {str(e)}"))
        
        return redirect(url_for("admin_panel", error=True, error_msg="No se ha seleccionado ninguna imagen"))
    except Exception as e:
        print(f"Error actualizando imagen de curso: {e}")
        print(traceback.format_exc())
        db.registrar_log('error', 'Sistema', f'Error al actualizar imagen de curso: {e}')
        return redirect(url_for("admin_panel", error=True, error_msg=f"Error al actualizar la imagen del curso: {str(e)}"))

@app.route("/crear_profesor", methods=["POST"])
def crear_profesor():
    cookie_val = request.cookies.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))
        
    # Verificar el rol del usuario
    user_id = int(cookie_val.split("_")[0])
    user_role = db.get_user_role(user_id)
    
    # Solo permitir a roles 1 y 2
    if user_role not in [1, 2]:
        db.registrar_log('warning', f'Usuario ID: {user_id}', 'Intento no autorizado de crear profesor')
        return render_template("acceso_denegado.html")
    
    nombre = request.form.get("nombre")
    apellido = request.form.get("apellido")
    email = request.form.get("email")
    password = request.form.get("password")
    curso_id = request.form.get("curso_id")
    
    if not all([nombre, apellido, email, password, curso_id]):
        db.registrar_log('error', f'Usuario ID: {user_id}', 'Datos incompletos al crear profesor')
        return redirect(url_for("admin_panel", error=True, error_msg="Todos los campos son obligatorios"))
    
    # Validar longitud mínima de la contraseña
    if len(password) < 5:
        db.registrar_log('error', f'Usuario ID: {user_id}', 'Contraseña demasiado corta al crear profesor')
        return redirect(url_for("admin_panel", error=True, error_msg="La contraseña debe tener al menos 5 caracteres"))
    
    try:
        # Crear o actualizar profesor
        profesor_id = db.crear_profesor(nombre, apellido, email, password)
        
        if profesor_id:
            # Asignar profesor al curso
            db.asignar_profesor_curso(profesor_id, curso_id)
            db.registrar_log('info', 'Administrador', f'Nuevo profesor creado y asignado: {nombre} {apellido}, {email}')
            return redirect(url_for("admin_panel", profesor_added=True))
        else:
            db.registrar_log('error', f'Usuario ID: {user_id}', f'Error al crear profesor: {email}')
            return redirect(url_for("admin_panel", error=True, error_msg="Error al crear el profesor"))
    except Exception as e:
        print(f"Error creando profesor: {e}")
        db.registrar_log('error', 'Sistema', f'Error al crear profesor: {e}')
        return redirect(url_for("admin_panel", error=True, error_msg="Error al crear el profesor"))

@app.route("/asignar_profesor", methods=["POST"])
def asignar_profesor():
    cookie_val = request.cookies.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))
        
    # Verificar el rol del usuario
    user_id = int(cookie_val.split("_")[0])
    user_role = db.get_user_role(user_id)
    
    # Solo permitir a roles 1 y 2
    if user_role not in [1, 2]:
        db.registrar_log('warning', f'Usuario ID: {user_id}', 'Intento no autorizado de asignar profesor')
        return render_template("acceso_denegado.html")
    
    profesor_id = request.form.get("profesor_id")
    curso_id = request.form.get("curso_id")
    
    if not all([profesor_id, curso_id]):
        db.registrar_log('error', f'Usuario ID: {user_id}', 'Datos incompletos al asignar profesor')
        return redirect(url_for("admin_panel", error=True, error_msg="Seleccione profesor y curso"))
    
    try:
        # Asignar profesor al curso
        db.asignar_profesor_curso(profesor_id, curso_id)
        # Obtener información para el log
        profesor = db.get_user_by_id(profesor_id)
        curso = db.get_curso(curso_id)
        if profesor and curso:
            db.registrar_log('info', 'Administrador', f'Profesor {profesor["nombre"]} {profesor["apellido"]} asignado al curso: {curso["nombre"]}')
        return redirect(url_for("admin_panel", profesor_assigned=True))
    except Exception as e:
        print(f"Error asignando profesor: {e}")
        db.registrar_log('error', 'Sistema', f'Error al asignar profesor: {e}')
        return redirect(url_for("admin_panel", error=True, error_msg="Error al asignar el profesor"))

if __name__ == "__main__":
    db.reset_activos()
    # Registrar inicio del servidor
    db.registrar_log('info', 'Sistema', 'Servidor iniciado')
    app.run(debug=True)