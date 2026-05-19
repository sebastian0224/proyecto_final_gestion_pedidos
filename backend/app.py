import os
from typing import Literal
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from pydantic import BaseModel

# --- Variables de Entorno Obligatorias ---
# Asegúrate de configurar estas variables en tu entorno antes de ejecutar la app
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/pedidos_db")
NODE_NAME = os.environ.get("NODE_NAME", "Nodo_A")

# --- Configuración de SQLAlchemy ---
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Modelo de Base de Datos
class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    customer = Column(String, nullable=False)
    product = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    status = Column(String, nullable=False, default="pendiente")

# Crear las tablas automáticamente si no existen
# Usamos un try-except para evitar bloqueos si ambos nodos intentan crearla al mismo tiempo
try:
    Base.metadata.create_all(bind=engine)
except Exception:
    pass

# --- Modelos de Pydantic para Validación ---
# Restricción de estados permitidos
OrderStatus = Literal['pendiente', 'en proceso', 'enviado', 'entregado']

class OrderCreate(BaseModel):
    customer: str
    product: str
    quantity: int = 1
    status: OrderStatus = 'pendiente'

class OrderUpdate(BaseModel):
    status: OrderStatus

# --- Configuración de FastAPI ---
app = FastAPI(title="API Gestión de Pedidos Distribuido")

# Configurar middleware CORS para Next.js
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Permite peticiones de cualquier origen
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependencia para obtener la sesión de la base de datos
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Endpoints ---

@app.get("/api/orders")
def get_orders(db: Session = Depends(get_db)):
    orders = db.query(Order).all()
    # Mapear los modelos de SQLAlchemy a diccionarios de forma sencilla
    orders_list = [
        {
            "id": order.id,
            "customer": order.customer,
            "product": order.product,
            "quantity": order.quantity,
            "status": order.status
        }
        for order in orders
    ]
    return {"orders": orders_list, "processed_by": NODE_NAME}

@app.post("/api/orders", status_code=201)
def create_order(order_in: OrderCreate, db: Session = Depends(get_db)):
    # Compatible con Pydantic v1 (dict) y v2 (model_dump)
    order_data = order_in.model_dump() if hasattr(order_in, 'model_dump') else order_in.dict()
    
    new_order = Order(**order_data)
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    
    return {
        "id": new_order.id,
        "customer": new_order.customer,
        "product": new_order.product,
        "quantity": new_order.quantity,
        "status": new_order.status,
        "processed_by": NODE_NAME
    }

@app.put("/api/orders/{order_id}")
def update_order(order_id: int, order_in: OrderUpdate, db: Session = Depends(get_db)):
    db_order = db.query(Order).filter(Order.id == order_id).first()
    if not db_order:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    
    db_order.status = order_in.status
    db.commit()
    db.refresh(db_order)
    
    return {
        "id": db_order.id,
        "customer": db_order.customer,
        "product": db_order.product,
        "quantity": db_order.quantity,
        "status": db_order.status,
        "processed_by": NODE_NAME
    }

@app.delete("/api/orders/{order_id}")
def delete_order(order_id: int, db: Session = Depends(get_db)):
    db_order = db.query(Order).filter(Order.id == order_id).first()
    if not db_order:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    
    db.delete(db_order)
    db.commit()
    
    return {
        "message": f"Pedido {order_id} eliminado exitosamente",
        "processed_by": NODE_NAME
    }
