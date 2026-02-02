from pydantic import BaseModel
from typing import Optional

class User(BaseModel):
    id: Optional[int] = None
    nombre: str
    apellido: str
    email: str

class Course(BaseModel):
    id: Optional[int] = None
    nombre: str
    descripcion: str
    duracion: str
    disponibilidad: bool
