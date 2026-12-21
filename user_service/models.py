from sqlalchemy import Column, Integer, String, Boolean
from database import Base
from database import engine
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

def get_password_hash(password : str) -> str:
    return password_hash.hash(password)

def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    username = Column(String(100), unique=True, index=True)
    password = Column(String(100))
    role = Column(String(100))
    is_active = Column(Boolean, default=True)
    
    
    
def init_db():
    Base.metadata.create_all(bind=engine)
    