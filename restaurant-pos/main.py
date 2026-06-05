"""
main.py - Punto de entrada de la aplicación Restaurant POS
"""
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os

from config import connect_db, close_db
from routes import router


# ── Lifespan (startup / shutdown) ─────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    yield
    await close_db()


# ── Instancia FastAPI ──────────────────────────────────────────────────────────
app = FastAPI(
    title="Restaurant POS API",
    description="Sistema de Punto de Venta para Restaurante",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS ───────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # En producción: poner el dominio de Vercel
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Archivos estáticos ─────────────────────────────────────────────────────────
static_path = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_path):
    app.mount("/static", StaticFiles(directory=static_path), name="static")

# ── Rutas API ──────────────────────────────────────────────────────────────────
app.include_router(router, prefix="/api")

# ── Servir el SPA (Single Page App) ───────────────────────────────────────────
templates_path = os.path.join(os.path.dirname(__file__), "templates")

@app.get("/", response_class=HTMLResponse)
async def root():
    return FileResponse(os.path.join(templates_path, "login.html"))

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    return FileResponse(os.path.join(templates_path, "dashboard.html"))

@app.get("/clientes", response_class=HTMLResponse)
async def clientes_page():
    return FileResponse(os.path.join(templates_path, "clientes.html"))

@app.get("/productos", response_class=HTMLResponse)
async def productos_page():
    return FileResponse(os.path.join(templates_path, "productos.html"))

@app.get("/ventas", response_class=HTMLResponse)
async def ventas_page():
    return FileResponse(os.path.join(templates_path, "ventas.html"))

@app.get("/reportes", response_class=HTMLResponse)
async def reportes_page():
    return FileResponse(os.path.join(templates_path, "reportes.html"))


# ── Dev runner ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
