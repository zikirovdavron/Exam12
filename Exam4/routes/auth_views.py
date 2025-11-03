from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from db_config import get_db
from models import UserModel, Blacklist, Role
from schemas import UserSchema, UserLoginSchema, TokenSchema, UserResponse
from helpers import hash_password, verify_hash
from auth import sign_jwt
from dependencies import security, HTTPAuthorizationCredentials

auth_router=APIRouter()

@auth_router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_view(user_data: UserSchema, db: Session = Depends(get_db)):
    old_user=db.query(UserModel).filter(UserModel.email == user_data.email).first()
    if old_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")

    pas_hash=hash_password(user_data.password)
    new_user=UserModel(
        username=user_data.username,
        email=user_data.email,
        password_hash=pas_hash,
        role=Role.student
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@auth_router.post("/login", response_model=TokenSchema)
async def login_view(user_data: UserLoginSchema, db: Session=Depends(get_db)):
    user=db.query(UserModel).filter(UserModel.username==user_data.username).first()
    if not user or not verify_hash(user_data.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    
    token=sign_jwt(user.id, user.role.value)
    return token

@auth_router.post("/logout")
async def logout_view(
    db: Session=Depends(get_db), 
    credentials: HTTPAuthorizationCredentials=Depends(security)
):
    jwt_token=credentials.credentials
    blacklisted_token=Blacklist(jwt=jwt_token)
    db.add(blacklisted_token)
    db.commit()
    return {"message": "Successfully logged out"}