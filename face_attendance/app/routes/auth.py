from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import Optional

from app.database import get_db
from app.security import authenticate_user, create_access_token, get_current_user
from app.config import ACCESS_TOKEN_EXPIRE_MINUTES
from app.schemas import Token, User

router = APIRouter()

@router.post("/token", response_model=Token)
async def login_for_access_token(username: str, password: str, db: Session = Depends(get_db)):
    """
    Authenticate user and return access token
    """
    user = authenticate_user(username, password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token with expiration
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": username}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/users/me")
async def read_users_me(current_user: str = Depends(get_current_user)):
    """
    Get current authenticated user
    """
    return {"username": current_user, "email": None, "disabled": False}