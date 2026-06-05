"""
models.py - Esquemas Pydantic para validación y serialización
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


# ── Helpers ────────────────────────────────────────────────────────────────────
class PyObjectId(str):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        return str(v)


# ══════════════════════════════════════════════════════════════════════════════
# USUARIOS
# ══════════════════════════════════════════════════════════════════════════════
class RolUsuario(str, Enum):
    admin = "admin"
    cajero = "cajero"
    mesero = "mesero"


class UsuarioCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(..., min_length=6)
    rol: RolUsuario = RolUsuario.cajero


class UsuarioLogin(BaseModel):
    email: EmailStr
    password: str


class UsuarioOut(BaseModel):
    id: str
    nombre: str
    email: str
    rol: str
    creado_en: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    usuario: UsuarioOut


# ══════════════════════════════════════════════════════════════════════════════
# CLIENTES
# ══════════════════════════════════════════════════════════════════════════════
class ClienteCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100)
    email: Optional[EmailStr] = None
    telefono: Optional[str] = Field(None, max_length=20)
    direccion: Optional[str] = Field(None, max_length=200)
    notas: Optional[str] = Field(None, max_length=500)


class ClienteUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=2, max_length=100)
    email: Optional[EmailStr] = None
    telefono: Optional[str] = None
    direccion: Optional[str] = None
    notas: Optional[str] = None


class ClienteOut(BaseModel):
    id: str
    nombre: str
    email: Optional[str]
    telefono: Optional[str]
    direccion: Optional[str]
    notas: Optional[str]
    creado_en: datetime


# ══════════════════════════════════════════════════════════════════════════════
# PRODUCTOS
# ══════════════════════════════════════════════════════════════════════════════
class CategoriaProducto(str, Enum):
    entrada = "Entrada"
    plato_principal = "Plato Principal"
    postre = "Postre"
    bebida = "Bebida"
    otro = "Otro"


class ProductoCreate(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100)
    descripcion: Optional[str] = Field(None, max_length=300)
    precio: float = Field(..., gt=0)
    categoria: CategoriaProducto = CategoriaProducto.plato_principal
    codigo: Optional[str] = None
    stock: int = Field(0, ge=0)
    activo: bool = True


class ProductoUpdate(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    precio: Optional[float] = Field(None, gt=0)
    categoria: Optional[CategoriaProducto] = None
    codigo: Optional[str] = None
    stock: Optional[int] = Field(None, ge=0)
    activo: Optional[bool] = None


class ProductoOut(BaseModel):
    id: str
    nombre: str
    descripcion: Optional[str]
    precio: float
    categoria: str
    codigo: Optional[str]
    stock: int
    activo: bool
    creado_en: datetime


# ══════════════════════════════════════════════════════════════════════════════
# VENTAS
# ══════════════════════════════════════════════════════════════════════════════
class ItemVenta(BaseModel):
    producto_id: str
    nombre: str
    cantidad: int = Field(..., ge=1)
    precio_unitario: float = Field(..., gt=0)
    subtotal: float


class MetodoPago(str, Enum):
    efectivo = "efectivo"
    tarjeta = "tarjeta"
    transferencia = "transferencia"


class EstadoVenta(str, Enum):
    pendiente = "pendiente"
    completada = "completada"
    cancelada = "cancelada"


class VentaCreate(BaseModel):
    cliente_id: Optional[str] = None
    items: List[ItemVenta] = Field(..., min_length=1)
    metodo_pago: MetodoPago = MetodoPago.efectivo
    descuento: float = Field(0, ge=0, le=100)   # porcentaje
    notas: Optional[str] = None


class VentaOut(BaseModel):
    id: str
    folio: str
    cliente_id: Optional[str]
    cliente_nombre: Optional[str]
    items: List[ItemVenta]
    subtotal: float
    descuento_pct: float
    descuento_monto: float
    total: float
    metodo_pago: str
    estado: str
    notas: Optional[str]
    cajero_id: str
    cajero_nombre: str
    creado_en: datetime
