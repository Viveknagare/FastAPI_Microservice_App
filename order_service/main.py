from database import get_db
from models import init_db, OrderItems, Orders
from fastapi import Depends, FastAPI, HTTPException, Request
from sqlalchemy.orm import Session
from auth import get_admin_user, get_current_user, getProductService
from dtos import *

from dotenv import load_dotenv
load_dotenv()

app = FastAPI(
    title="Orders Service APIs",
    description="List of all APIs for Orders like Place Update Read"
)

init_db()


@app.get("/health")
def health():
    return {"status" : "ok from Product API"}

@app.post("/create-order")
def place_order(body : OrderCreate, user : dict = Depends(get_current_user), db : Session = Depends(get_db)):
    
    order = Orders(
        user_id = user.get("id"),
        username = user.get("username")
    )
    
    db.add(order)
    db.commit()
    db.refresh(order)
    
    items = body.items
    finalItems = []
    totalprice = 0
    
    for item in items:
        product = getProductService(item.product_id)
        if not product:
            db.delete(order)
            db.commit()
            raise HTTPException(status_code=400, detail="Please provide the correct product ID")
        if item.quantity > product.get("stock"):
            db.delete(order)
            db.commit()
            raise HTTPException(status_code=400, detail="Stock not available")
        
        price = item.quantity * product.get("price")
        current_product = {
            "product_id" : item.product_id,
            "product_name" : product.get("title"),
            "quantity" : item.quantity,
            "price" : price,
            "order_id" : order.id
        }
        totalprice += price
        
        ord = OrderItems(**current_product)
        finalItems.append(ord) #at the end final_items have list of OrderItems
        
    db.add_all(finalItems)
    
    order.total_price = totalprice
    db.commit()
    db.refresh(order)
    
    return {"status" : "Done", "order" : order}



@app.get("/get_orders")
def get_order(body : OrderCreate, user : dict = Depends(get_current_user), db : Session = Depends(get_db)):
    uId = user.get("id")
    orders = db.query(Orders).filter(Orders.user_id == uId).all()
    return orders
        
