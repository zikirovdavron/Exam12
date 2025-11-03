from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from db_config import get_db
from models import UserModel, Role, Blacklist
from auth import decode_jwt
security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> UserModel:
    token = credentials.credentials
    blacklisted_token = db.query(Blacklist).filter(Blacklist.jwt == token).first()
    if blacklisted_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Please login again")
    payload = decode_jwt(token)
    user_id = payload.get("user_id")
    user = db.query(UserModel).filter(UserModel.id == user_id, UserModel.is_active == True).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user
def is_admin(user: UserModel = Depends(get_current_user)):
    if user.role != Role.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return user

def is_teacher(user: UserModel = Depends(get_current_user)):
    if user.role != Role.teacher:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Teacher access required")
    return user