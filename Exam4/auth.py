import time
from typing import Dict
from fastapi import HTTPException, status
from jose import jwt, JWTError
from decouple import config

JWT_SECRET=config("SECRET_KEY")
JWT_ALGORITHM=config("ALGORITHM")

def sign_jwt(user_id: int, user_role: str) -> Dict[str, str]:
    payload={
        "user_id": user_id,
        "role": user_role,
        "expires": time.time() + 3600 
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return {"access_token": token}

def decode_jwt(token: str) -> dict:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        if payload["expires"] >= time.time():
            return payload
        else:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    