from fastapi import APIRouter, HTTPException, status
from app.schemas.user import UserCreate, Token
from app.core.security import get_password_hash, create_access_token

router = APIRouter()


@router.post("/auth/register", status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate):
    hashed_password = get_password_hash(user_in.password)
    # TODO: persist user to database
    return {"message": "User created", "email": user_in.email}


@router.post("/auth/login", response_model=Token)
async def login(email: str, password: str):
    # TODO: look up user from database
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
