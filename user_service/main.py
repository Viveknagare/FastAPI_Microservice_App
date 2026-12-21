from fastapi import FastAPI, Depends, HTTPException
from models import init_db, User, get_password_hash, verify_password
from database import get_db
from auth import get_current_user, get_admin_user
from dtos import UserRegisterDto, UserResponse, UserLoginDto
from sqlalchemy.orm import Session
import jwt, os, datetime
from dotenv import load_dotenv

load_dotenv()

JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM=os.getenv("JWT_ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES=os.getenv("ACCESS_TOKEN_EXPIRE_MINUTE", "15") #while getting this value from env, it fetches it as str by default so make sure to convert the min in int. If its unable to read then take the value as 15 minutes

app = FastAPI(
    title="User Service Application",
    description="Here we have APIS to Authenticate the user like register, login and get user_details"
)

init_db()

@app.get("/health")
def health():
    return {"status" : "ok"}

@app.post("/signup", status_code=201, response_model=UserResponse)
def register(user : UserRegisterDto, db : Session = Depends(get_db)):
    #Register a new user
    isUser = db.query(User).filter(User.username == user.username).first()
    if isUser:
        return HTTPException(status_code=400, detail={"error" : "This username already exists"})
    
    user = User(
        name = user.name,
        username = user.username,
        password = get_password_hash(user.password),
        role = user.role
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return user

@app.post("/login", status_code=200)
def login(user : UserLoginDto, db : Session = Depends(get_db)):
    isUser = db.query(User).filter(user.username == User.username).first()
    if not isUser:
        return HTTPException(status_code=404, detail={"error" : "No user found with the username"})
    
    if not verify_password(user.password, isUser.password):
        return HTTPException(status_code=404, detail={"error" : "entered wrong password"})
    
    now = datetime.datetime.now()
    exp = now + datetime.timedelta(minutes=int(ACCESS_TOKEN_EXPIRE_MINUTES))
    print(now)
    print(exp)
    
    payload = {
        "id" : isUser.id,
        "username": isUser.username,
        "name" : isUser.name,
        "role" : isUser.role,
        "exp" : exp
    }
    
    token = jwt.encode(payload=payload, key = JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    
    # we can also return like this
    userObj = isUser.__dict__
    userObj.pop("password")
    return {"token" : token, **userObj}

    # we can also return like this but better way is using pydantic only
    # return {"token" : token, **isUser.__dict__, "password" : None}
    
      
@app.get("/me", response_model=UserResponse)  
def me(user : User = Depends(get_current_user)):
    return user

@app.get("/users", response_model=list[UserResponse])
def get_all_user(user : User = Depends(get_admin_user), db : Session = Depends(get_db)):
    allUsers = db.query(User).all()
    return allUsers