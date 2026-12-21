from datetime import datetime, timedelta
import os
from database import get_db, engine,Base
from models import init_db
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request
import jwt
from sqlalchemy.orm import Session

load_dotenv()

app = FastAPI(
    title="Product Service APIs",
    description="List of all APIs for product like Create Update Delete"
)

init_db()


@app.get("/health")
def health():
    return {"status" : "ok"}
