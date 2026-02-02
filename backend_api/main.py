from fastapi import FastAPI
from backend_api.users import router as users_router
from backend_api.courses import router as courses_router

app = FastAPI()

app.include_router(users_router, prefix="/users", tags=["Usuarios"])
app.include_router(courses_router, prefix="/courses", tags=["Cursos"])



