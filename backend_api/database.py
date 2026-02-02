import os
from dotenv import load_dotenv
import pymysql

# ✅ Cargar .env desde la raíz del proyecto
dotenv_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env"))
load_dotenv(dotenv_path=dotenv_path)

# ✅ Para comprobar en consola
print("USUARIO CARGADO:", os.getenv("MYSQL_USER"))

# Conexión a MySQL
connection = pymysql.connect(
    host=os.getenv("MYSQL_HOST"),
    user=os.getenv("MYSQL_USER"),
    password=os.getenv("MYSQL_PASSWORD"),
    database=os.getenv("MYSQL_DATABASE"),
    port=int(os.getenv("MYSQL_PORT", 3306)),
    cursorclass=pymysql.cursors.DictCursor
)
