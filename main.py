from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine
from models import Base
from auth import router as auth_router
import uvicorn

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # OK pour dev, en prod restreins aux domaines de ton app
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Création des tables (en dev, pour la prod on utilisera Alembic)
Base.metadata.create_all(bind=engine)

# Inclusion du routeur d'authentification
app.include_router(auth_router)

@app.get("/")
def root():
    return {"message": "Backend Cash Points OK"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)