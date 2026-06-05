"""
routes.py - Todos los endpoints de la API REST
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from bson import ObjectId
from datetime import datetime
import io, re

from config import get_db
from models import (
    UsuarioCreate, UsuarioLogin, Token, UsuarioOut,
    ClienteCreate, ClienteUpdate, ClienteOut,
    ProductoCreate, ProductoUpdate, ProductoOut,
    VentaCreate, VentaOut,
)
from auth import (
    hash_password, verify_password, create_access_token,
    get_current_user, require_admin,
)

router = APIRouter()

# ── helpers ────────────────────────────────────────────────────────────────────
def oid(id_str: str):
    try:
        return ObjectId(id_str)
    except Exception:
        raise HTTPException(status_code=400, detail="ID inválido")

def fmt_user(u) -> dict:
    return {"id": str(u["_id"]), "nombre": u["nombre"],
            "email": u["email"], "rol": u["rol"],
            "creado_en": u.get("creado_en", datetime.utcnow())}

def fmt_cliente(c) -> dict:
    return {"id": str(c["_id"]), "nombre": c["nombre"],
            "email": c.get("email"), "telefono": c.get("telefono"),
            "direccion": c.get("direccion"), "notas": c.get("notas"),
            "creado_en": c.get("creado_en", datetime.utcnow())}

def fmt_producto(p) -> dict:
    return {"id": str(p["_id"]), "nombre": p["nombre"],
            "descripcion": p.get("descripcion"), "precio": p["precio"],
            "categoria": p["categoria"], "codigo": p.get("codigo"),
            "stock": p.get("stock", 0), "activo": p.get("activo", True),
            "creado_en": p.get("creado_en", datetime.utcnow())}


# ══════════════════════════════════════════════════════════════════════════════
# AUTH
# ══════════════════════════════════════════════════════════════════════════════
@router.post("/auth/register", response_model=Token, status_code=201)
async def register(body: UsuarioCreate, db=Depends(get_db)):
    if await db.usuarios.find_one({"email": body.email}):
        raise HTTPException(400, "Email ya registrado")
    doc = {
        "nombre": body.nombre,
        "email": body.email,
        "password_hash": hash_password(body.password),
        "rol": body.rol.value,
        "creado_en": datetime.utcnow(),
    }
    result = await db.usuarios.insert_one(doc)
    doc["_id"] = result.inserted_id
    token = create_access_token({"sub": str(result.inserted_id)})
    return {"access_token": token, "usuario": fmt_user(doc)}


@router.post("/auth/login", response_model=Token)
async def login(body: UsuarioLogin, db=Depends(get_db)):
    user = await db.usuarios.find_one({"email": body.email})
    if not user or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(401, "Credenciales incorrectas")
    token = create_access_token({"sub": str(user["_id"])})
    return {"access_token": token, "usuario": fmt_user(user)}


@router.get("/auth/me", response_model=UsuarioOut)
async def me(current=Depends(get_current_user)):
    return fmt_user(current)


# ══════════════════════════════════════════════════════════════════════════════
# CLIENTES
# ══════════════════════════════════════════════════════════════════════════════
@router.get("/clientes")
async def list_clientes(q: str = "", db=Depends(get_db), _=Depends(get_current_user)):
    filtro = {"nombre": {"$regex": q, "$options": "i"}} if q else {}
    clientes = await db.clientes.find(filtro).sort("nombre", 1).to_list(500)
    return [fmt_cliente(c) for c in clientes]


@router.post("/clientes", status_code=201)
async def create_cliente(body: ClienteCreate, db=Depends(get_db), _=Depends(get_current_user)):
    if body.email and await db.clientes.find_one({"email": body.email}):
        raise HTTPException(400, "Email ya registrado")
    doc = {**body.model_dump(), "creado_en": datetime.utcnow()}
    r = await db.clientes.insert_one(doc)
    doc["_id"] = r.inserted_id
    return fmt_cliente(doc)


@router.get("/clientes/{id}")
async def get_cliente(id: str, db=Depends(get_db), _=Depends(get_current_user)):
    c = await db.clientes.find_one({"_id": oid(id)})
    if not c:
        raise HTTPException(404, "Cliente no encontrado")
    return fmt_cliente(c)


@router.put("/clientes/{id}")
async def update_cliente(id: str, body: ClienteUpdate, db=Depends(get_db), _=Depends(get_current_user)):
    changes = {k: v for k, v in body.model_dump().items() if v is not None}
    if not changes:
        raise HTTPException(400, "Sin cambios")
    r = await db.clientes.update_one({"_id": oid(id)}, {"$set": changes})
    if r.matched_count == 0:
        raise HTTPException(404, "Cliente no encontrado")
    c = await db.clientes.find_one({"_id": oid(id)})
    return fmt_cliente(c)


@router.delete("/clientes/{id}", status_code=204)
async def delete_cliente(id: str, db=Depends(get_db), _=Depends(require_admin)):
    r = await db.clientes.delete_one({"_id": oid(id)})
    if r.deleted_count == 0:
        raise HTTPException(404, "Cliente no encontrado")


# ══════════════════════════════════════════════════════════════════════════════
# PRODUCTOS
# ══════════════════════════════════════════════════════════════════════════════
@router.get("/productos")
async def list_productos(q: str = "", activo: bool = True,
                         db=Depends(get_db), _=Depends(get_current_user)):
    filtro: dict = {"activo": activo}
    if q:
        filtro["nombre"] = {"$regex": q, "$options": "i"}
    prods = await db.productos.find(filtro).sort("nombre", 1).to_list(1000)
    return [fmt_producto(p) for p in prods]


@router.post("/productos", status_code=201)
async def create_producto(body: ProductoCreate, db=Depends(get_db), _=Depends(get_current_user)):
    doc = {**body.model_dump(), "creado_en": datetime.utcnow()}
    r = await db.productos.insert_one(doc)
    doc["_id"] = r.inserted_id
    return fmt_producto(doc)


@router.get("/productos/{id}")
async def get_producto(id: str, db=Depends(get_db), _=Depends(get_current_user)):
    p = await db.productos.find_one({"_id": oid(id)})
    if not p:
        raise HTTPException(404, "Producto no encontrado")
    return fmt_producto(p)


@router.put("/productos/{id}")
async def update_producto(id: str, body: ProductoUpdate,
                          db=Depends(get_db), _=Depends(get_current_user)):
    changes = {k: v for k, v in body.model_dump().items() if v is not None}
    if not changes:
        raise HTTPException(400, "Sin cambios")
    r = await db.productos.update_one({"_id": oid(id)}, {"$set": changes})
    if r.matched_count == 0:
        raise HTTPException(404, "Producto no encontrado")
    p = await db.productos.find_one({"_id": oid(id)})
    return fmt_producto(p)


@router.delete("/productos/{id}", status_code=204)
async def delete_producto(id: str, db=Depends(get_db), _=Depends(require_admin)):
    r = await db.productos.delete_one({"_id": oid(id)})
    if r.deleted_count == 0:
        raise HTTPException(404, "Producto no encontrado")


# ══════════════════════════════════════════════════════════════════════════════
# VENTAS
# ══════════════════════════════════════════════════════════════════════════════
async def gen_folio(db) -> str:
    today = datetime.utcnow().strftime("%Y%m%d")
    count = await db.ventas.count_documents({}) + 1
    return f"V{today}-{count:04d}"


@router.post("/ventas", status_code=201)
async def create_venta(body: VentaCreate, db=Depends(get_db),
                       current=Depends(get_current_user)):
    subtotal = sum(i.cantidad * i.precio_unitario for i in body.items)
    descuento_monto = round(subtotal * body.descuento / 100, 2)
    total = round(subtotal - descuento_monto, 2)

    cliente_nombre = None
    if body.cliente_id:
        c = await db.clientes.find_one({"_id": oid(body.cliente_id)})
        if c:
            cliente_nombre = c["nombre"]

    doc = {
        "folio": await gen_folio(db),
        "cliente_id": body.cliente_id,
        "cliente_nombre": cliente_nombre,
        "items": [i.model_dump() for i in body.items],
        "subtotal": subtotal,
        "descuento_pct": body.descuento,
        "descuento_monto": descuento_monto,
        "total": total,
        "metodo_pago": body.metodo_pago.value,
        "estado": "completada",
        "notas": body.notas,
        "cajero_id": str(current["_id"]),
        "cajero_nombre": current["nombre"],
        "creado_en": datetime.utcnow(),
    }

    # Descontar stock
    for item in body.items:
        await db.productos.update_one(
            {"_id": oid(item.producto_id)},
            {"$inc": {"stock": -item.cantidad}}
        )

    r = await db.ventas.insert_one(doc)
    doc["id"] = str(r.inserted_id)
    return doc


@router.get("/ventas")
async def list_ventas(fecha_inicio: str = None, fecha_fin: str = None,
                      db=Depends(get_db), _=Depends(get_current_user)):
    filtro = {}
    if fecha_inicio or fecha_fin:
        filtro["creado_en"] = {}
        if fecha_inicio:
            filtro["creado_en"]["$gte"] = datetime.fromisoformat(fecha_inicio)
        if fecha_fin:
            filtro["creado_en"]["$lte"] = datetime.fromisoformat(fecha_fin)
    ventas = await db.ventas.find(filtro).sort("creado_en", -1).to_list(500)
    for v in ventas:
        v["id"] = str(v.pop("_id"))
    return ventas


@router.get("/ventas/{id}")
async def get_venta(id: str, db=Depends(get_db), _=Depends(get_current_user)):
    v = await db.ventas.find_one({"_id": oid(id)})
    if not v:
        raise HTTPException(404, "Venta no encontrada")
    v["id"] = str(v.pop("_id"))
    return v


# ── Ticket en texto plano ──────────────────────────────────────────────────────
@router.get("/ventas/{id}/ticket")
async def get_ticket(id: str, db=Depends(get_db), _=Depends(get_current_user)):
    v = await db.ventas.find_one({"_id": oid(id)})
    if not v:
        raise HTTPException(404, "Venta no encontrada")

    lines = [
        "═" * 40,
        "      🍽️  RESTAURANTE POS",
        "═" * 40,
        f"  Folio : {v['folio']}",
        f"  Fecha : {v['creado_en'].strftime('%d/%m/%Y %H:%M')}",
        f"  Cajero: {v['cajero_nombre']}",
        f"  Cliente: {v.get('cliente_nombre') or 'Público general'}",
        "─" * 40,
        f"{'PRODUCTO':<20} {'CANT':>4} {'P.U':>7} {'SUB':>7}",
        "─" * 40,
    ]
    for it in v["items"]:
        lines.append(
            f"{it['nombre'][:20]:<20} {it['cantidad']:>4} "
            f"{it['precio_unitario']:>7.2f} {it['subtotal']:>7.2f}"
        )
    lines += [
        "─" * 40,
        f"{'Subtotal':>32}: ${v['subtotal']:>7.2f}",
        f"{'Descuento (' + str(v['descuento_pct']) + '%)':>32}: ${v['descuento_monto']:>7.2f}",
        f"{'TOTAL':>32}: ${v['total']:>7.2f}",
        f"{'Pago':>32}: {v['metodo_pago'].upper()}",
        "═" * 40,
        "       ¡Gracias por su visita!",
        "═" * 40,
    ]
    ticket_text = "\n".join(lines)
    return StreamingResponse(
        io.BytesIO(ticket_text.encode("utf-8")),
        media_type="text/plain",
        headers={"Content-Disposition": f"attachment; filename=ticket_{v['folio']}.txt"},
    )


# ══════════════════════════════════════════════════════════════════════════════
# REPORTES
# ══════════════════════════════════════════════════════════════════════════════
@router.get("/reportes/resumen")
async def reporte_resumen(fecha_inicio: str = None, fecha_fin: str = None,
                          db=Depends(get_db), _=Depends(get_current_user)):
    filtro: dict = {"estado": "completada"}
    if fecha_inicio or fecha_fin:
        filtro["creado_en"] = {}
        if fecha_inicio:
            filtro["creado_en"]["$gte"] = datetime.fromisoformat(fecha_inicio)
        if fecha_fin:
            filtro["creado_en"]["$lte"] = datetime.fromisoformat(fecha_fin)

    pipeline_total = [
        {"$match": filtro},
        {"$group": {"_id": None, "total": {"$sum": "$total"},
                    "count": {"$sum": 1}, "promedio": {"$avg": "$total"}}},
    ]
    pipeline_por_dia = [
        {"$match": filtro},
        {"$group": {"_id": {"$dateToString": {"format": "%Y-%m-%d", "date": "$creado_en"}},
                    "total": {"$sum": "$total"}, "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}},
    ]
    pipeline_top = [
        {"$match": filtro},
        {"$unwind": "$items"},
        {"$group": {"_id": "$items.nombre",
                    "cantidad": {"$sum": "$items.cantidad"},
                    "ingresos": {"$sum": "$items.subtotal"}}},
        {"$sort": {"cantidad": -1}},
        {"$limit": 10},
    ]

    res_total = await db.ventas.aggregate(pipeline_total).to_list(1)
    res_dias = await db.ventas.aggregate(pipeline_por_dia).to_list(365)
    res_top = await db.ventas.aggregate(pipeline_top).to_list(10)

    total_info = res_total[0] if res_total else {"total": 0, "count": 0, "promedio": 0}
    total_info.pop("_id", None)

    productos_stock = await db.productos.find({"activo": True}).to_list(1000)
    inventario = [{"nombre": p["nombre"], "stock": p.get("stock", 0),
                   "precio": p["precio"]} for p in productos_stock]

    return {
        "resumen": total_info,
        "ventas_por_dia": [{"fecha": d["_id"], "total": d["total"], "count": d["count"]}
                           for d in res_dias],
        "top_productos": [{"nombre": t["_id"], "cantidad": t["cantidad"],
                           "ingresos": t["ingresos"]} for t in res_top],
        "inventario": inventario,
    }
