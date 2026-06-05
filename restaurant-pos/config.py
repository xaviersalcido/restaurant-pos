"""
config.py - Configuración global y conexión a MongoDB Atlas
"""
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

# ── Configuración ──────────────────────────────────────────────────────────────
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "restaurant_pos")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 1440))

# ── Cliente MongoDB (singleton) ────────────────────────────────────────────────
class Database:
    client: AsyncIOMotorClient = None
    db = None

db_state = Database()


async def connect_db():
    """Abre la conexión a MongoDB Atlas al arrancar la app."""
    db_state.client = AsyncIOMotorClient(MONGODB_URI)
    db_state.db = db_state.client[DATABASE_NAME]

    # Índices únicos
    await db_state.db.usuarios.create_index("email", unique=True)
    await db_state.db.productos.create_index("codigo", unique=True, sparse=True)
    await db_state.db.clientes.create_index("email", unique=True, sparse=True)

    print(f"✅  Conectado a MongoDB Atlas · base: {DATABASE_NAME}")


async def close_db():
    """Cierra la conexión al apagar la app."""
    if db_state.client:
        db_state.client.close()
        print("🔌  Conexión a MongoDB cerrada")


def get_db():
    """Devuelve la instancia de la base de datos."""
    return db_state.db
