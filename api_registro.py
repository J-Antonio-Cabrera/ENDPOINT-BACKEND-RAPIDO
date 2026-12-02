
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, Literal

# =========================================================
# CONFIGURACION DE LA API
# =========================================================

app = FastAPI(
    title="User Registration API",
    description="API para el registro de usuarios",
    version="1.0.0"
)

# =========================================================
# BASE DE DATOS SIMULADA EN MEMORIA
# =========================================================

users_db: dict[str, dict] = {}


# =========================================================
# MODELO PARA REGISTRAR USUARIOS
# =========================================================

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None

    # Nuevo campo: solo permite usuario o admin.
    # Si no se especifica, el valor sera usuario.
    rol: Literal["usuario", "admin"] = "usuario"

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError(
                "La contraseña debe tener al menos 8 caracteres"
            )
        return v


# =========================================================
# ENDPOINT PARA REGISTRAR USUARIOS
# =========================================================

@app.post("/users/register", status_code=201)
async def register_user(user: UserCreate):
    """
    Registra un usuario nuevo.

    email: correo electronico valido
    password: minimo 8 caracteres
    full_name: nombre completo opcional
    rol: usuario o admin; por defecto usuario
    """

    # Comprobar si el correo ya existe
    if user.email in users_db:
        raise HTTPException(
            status_code=409,
            detail="El usuario con este correo ya existe"
        )

    # Guardar los datos del usuario
    users_db[user.email] = {
        "email": user.email,
        "password": user.password,
        "full_name": user.full_name,
        "rol": user.rol
    }

    # Respuesta del registro
    return {
        "message": "Usuario registrado correctamente",
        "email": user.email,
        "full_name": user.full_name,
        "rol": user.rol
    }


# =========================================================
# ENDPOINT PARA CONSULTAR LOS USUARIOS REGISTRADOS
# =========================================================

@app.get("/users")
async def get_users():
    """
    Devuelve la lista de usuarios registrados.
    No muestra las contraseñas.
    """

    return {
        "total": len(users_db),
        "users": [
            {
                "email": user["email"],
                "full_name": user["full_name"],
                "rol": user["rol"]
            }
            for user in users_db.values()
        ]
    }


# =========================================================
# ENDPOINT PRINCIPAL
# =========================================================

@app.get("/")
async def inicio():
    return {
        "message": "Bienvenido a User Registration API",
        "docs": "/docs",
        "version": "1.0.0"
    }


# =========================================================
# PARA EJECUTAR LA API
# =========================================================
# En la terminal ejecuta:
#
# uvicorn api_registro:app --reload --host 0.0.0.0 --port 8000
#
# Despues abre:
# http://127.0.0.1:8000
# http://127.0.0.1:8000/docs
# =========================================================
