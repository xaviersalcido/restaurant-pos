# 🍽 RestoPOS — Sistema de Punto de Venta para Restaurante

Sistema POS completo construido con **FastAPI + MongoDB Atlas**, desplegable en **Vercel**.

---

## 📁 Estructura del Proyecto

```
restaurant-pos/
├── main.py              ← Punto de entrada FastAPI + rutas de páginas
├── config.py            ← Conexión a MongoDB Atlas
├── routes.py            ← Todos los endpoints API REST
├── models.py            ← Esquemas Pydantic
├── auth.py              ← JWT auth utilities
├── requirements.txt     ← Dependencias Python
├── vercel.json          ← Configuración para Vercel
├── .env.example         ← Variables de entorno de ejemplo
│
├── static/
│   ├── css/
│   │   └── pos.css      ← Sistema de diseño completo
│   └── js/
│       └── pos.js       ← Utilidades compartidas (API helper, auth, etc.)
│
└── templates/
    ├── login.html       ← Inicio de sesión y registro
    ├── dashboard.html   ← Panel principal con estadísticas
    ├── ventas.html      ← Módulo de ventas (carrito + ticket)
    ├── productos.html   ← CRUD de productos
    ├── clientes.html    ← CRUD de clientes
    └── reportes.html    ← Reportes con filtros por fecha
```

---

## 🗄 Esquemas de Base de Datos (MongoDB)

### Colección `usuarios`
```json
{
  "_id":           ObjectId,
  "nombre":        String,
  "email":         String (único),
  "password_hash": String,
  "rol":           "admin" | "cajero" | "mesero",
  "creado_en":     Date
}
```

### Colección `productos`
```json
{
  "_id":         ObjectId,
  "nombre":      String,
  "descripcion": String?,
  "precio":      Number,
  "categoria":   "Entrada" | "Plato Principal" | "Postre" | "Bebida" | "Otro",
  "codigo":      String? (único),
  "stock":       Number,
  "activo":      Boolean,
  "creado_en":   Date
}
```

### Colección `clientes`
```json
{
  "_id":       ObjectId,
  "nombre":    String,
  "email":     String? (único),
  "telefono":  String?,
  "direccion": String?,
  "notas":     String?,
  "creado_en": Date
}
```

### Colección `ventas`
```json
{
  "_id":            ObjectId,
  "folio":          String ("V20241201-0001"),
  "cliente_id":     String?,
  "cliente_nombre": String?,
  "items": [
    {
      "producto_id":    String,
      "nombre":         String,
      "cantidad":       Number,
      "precio_unitario": Number,
      "subtotal":       Number
    }
  ],
  "subtotal":       Number,
  "descuento_pct":  Number,
  "descuento_monto": Number,
  "total":          Number,
  "metodo_pago":    "efectivo" | "tarjeta" | "transferencia",
  "estado":         "pendiente" | "completada" | "cancelada",
  "notas":          String?,
  "cajero_id":      String,
  "cajero_nombre":  String,
  "creado_en":      Date
}
```

---

## 🚀 Configuración Local

### 1. Clonar y crear entorno virtual
```bash
git clone <repo-url>
cd restaurant-pos
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Variables de entorno
```bash
cp .env.example .env
# Edita .env con tu URI de MongoDB Atlas
```

### 3. Correr en desarrollo
```bash
python main.py
# Abre: http://localhost:8000
```

---

## ☁️ Despliegue en Vercel

### 1. Instalar Vercel CLI
```bash
npm i -g vercel
```

### 2. Configurar variables de entorno en Vercel
```bash
vercel env add MONGODB_URI
vercel env add SECRET_KEY
```

### 3. Desplegar
```bash
vercel --prod
```

---

## 🔌 API Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/api/auth/register` | Registrar usuario |
| POST | `/api/auth/login` | Iniciar sesión |
| GET | `/api/auth/me` | Usuario actual |
| GET/POST | `/api/clientes` | Listar / Crear clientes |
| GET/PUT/DELETE | `/api/clientes/{id}` | CRUD cliente |
| GET/POST | `/api/productos` | Listar / Crear productos |
| GET/PUT/DELETE | `/api/productos/{id}` | CRUD producto |
| GET/POST | `/api/ventas` | Listar / Crear ventas |
| GET | `/api/ventas/{id}` | Detalle venta |
| GET | `/api/ventas/{id}/ticket` | Ticket en texto |
| GET | `/api/reportes/resumen` | Reportes con filtros |

---

## 🛡 Seguridad
- Contraseñas hasheadas con **bcrypt**
- Autenticación via **JWT** (1440 min = 24h)
- Rutas de eliminar/admin requieren rol `admin`
- CORS configurable por dominio en producción

---

## 📝 Notas para Producción
1. Cambia `SECRET_KEY` por un valor largo y aleatorio
2. Restringe los orígenes CORS al dominio de Vercel
3. Activa MongoDB Atlas **IP Access** solo para las IPs de Vercel
4. Considera usar **Vercel Edge Config** para variables sensibles
