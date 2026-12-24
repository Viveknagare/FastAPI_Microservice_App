from database import get_db
from models import init_db, Products
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request
from sqlalchemy.orm import Session
from auth import get_admin_user
from dtos import *

load_dotenv()

app = FastAPI(
    title="Product Service APIs",
    description="List of all APIs for product like Create Update Delete"
)

init_db()


@app.get("/health")
def health():
    return {"status" : "ok from Product API"}

@app.post("/create", response_model= ProductResponseDTO)
def create_new_product(body : CreateProductDTO, user : dict = Depends(get_admin_user), db : Session = Depends(get_db)):
    product = Products(
        title = body.title,
        description = body.description,
        price = body.price,
        stock = body.stock,
        is_active = body.is_active
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    
    return product

@app.get("/all", response_model=list[ProductResponseDTO])
def get_all( db : Session = Depends(get_db)):
    products = db.query(Products).all()
    return products


@app.get("/one/{pId}", response_model=ProductResponseDTO)
def get_one_product(pId : int, db : Session = Depends(get_db)):
    product = db.query(Products).filter(Products.id == pId).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product ID is incorrect")
    return product
    
    
    
@app.post("/update", response_model= ProductResponseDTO)
def create_new_product(body : UpdateProductDTO, user : dict = Depends(get_admin_user), db : Session = Depends(get_db)):
    
    pId = body.id #we can directly pass the body.id in filter as well, or we can also pass it as path params or query params
    
    product = db.query(Products).filter(Products.id == pId).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product ID is incorrect")
    
    if body.title:
        product.title = body.title
        
    if body.price:
        product.price = body.price
        
    if body.description:
        product.description = body.description
        
    if body.stock:
        product.stock = body.stock
        
    if body.is_active:
        product.is_active = body.is_active

    db.commit()
    db.refresh(product)
    
    return product


@app.delete("/delete/{pId}")
def get_one_product(pId : int, user : dict = Depends(get_admin_user), db : Session = Depends(get_db)):
    product = db.query(Products).filter(Products.id == pId).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product ID is incorrect")
    
    db.delete(product)
    db.commit()
    
    return {"message" : "Product deleted successfully..."}
    