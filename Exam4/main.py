from fastapi import FastAPI
from db_config import engine
from models import BaseModel
from routes.auth_views import auth_router
from routes.course_views import course_router
from routes.user_views import user_router
import uvicorn
BaseModel.metadata.create_all(bind=engine)
app = FastAPI(title="SoftClub CRM")

app.include_router(auth_router, prefix="/auth", tags=["Auth"])
app.include_router(course_router, tags=["Courses"])
app.include_router(user_router, tags=["Users & Progress"])

@app.get("/")
def root():
    return {"message": "Welcome to SoftClub CRM API"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

# UPDATE users SET role = 'Admin' WHERE id = 1;
# UPDATE users SET role = 'Teacher' WHERE id = 2;