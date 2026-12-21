from fastapi import Request, HTTPException, Depends
import jwt, os
from database import get_db
from sqlalchemy.orm import Session
from models import User

JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM=os.getenv("JWT_ALGORITHM")

def get_current_user(request : Request) -> User:
    token = request.headers.get("authorization", None)
    print(token)
    
    if not token:
        raise HTTPException(status_code=401, detail="You are unauthorized")
    
    token = token.split(" ")[-1]
    
    try:
        payload = jwt.decode(token, key=JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401,detail="Invalid Token")
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401,detail="Token expired")


        
def get_admin_user(user : dict = Depends(get_current_user)) -> dict:
    if user.get("role", "user") != "admin":
        raise HTTPException(status_code=401, detail="You are unauthorized to access this. Only admin can access")
    return user

