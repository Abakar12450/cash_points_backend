from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import SessionLocal
from models import User

router = APIRouter(prefix="/auth", tags=["Auth"])

# --- DB ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- SCHEMAS ---
class RegisterRequest(BaseModel):
    email: str | None = None
    phone: str | None = None
    password: str

class LoginRequest(BaseModel):
    email: str | None = None
    phone: str | None = None
    password: str

class AddPointsRequest(BaseModel):
    points: int

class UpdateProfileRequest(BaseModel):
    email: str | None = None
    phone: str | None = None
    password: str | None = None

class WithdrawRequest(BaseModel):
    points_to_withdraw: int

# --- ROUTES ---
@router.post("/register")
def register_user(data: RegisterRequest, db: Session = Depends(get_db)):
    if not data.email and not data.phone:
        raise HTTPException(
            status_code=400,
            detail="Email ou téléphone requis"
        )

    user = User(
        email=data.email,
        phone=data.phone,
        password=data.password,
        points=0  # valeur par défaut si tu veux initialiser les points
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "message": "Utilisateur créé",
        "user_id": user.id
    }


@router.post("/login")
def login_user(data: LoginRequest, db: Session = Depends(get_db)):
    if not data.email and not data.phone:
        raise HTTPException(status_code=400, detail="Email ou téléphone requis")

    # Chercher utilisateur par email ou téléphone
    user = None
    if data.email:
        user = db.query(User).filter(User.email == data.email).first()
    elif data.phone:
        user = db.query(User).filter(User.phone == data.phone).first()

    if not user or user.password != data.password:
        raise HTTPException(status_code=401, detail="Email/Phone ou mot de passe incorrect")

    return {
        "message": "Connexion réussie",
        "user_id": user.id,
        "points": user.points
    }


@router.get("/profile/{user_id}")
def get_profile(
    user_id: int = Path(..., description="ID de l'utilisateur"),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")

    return {
        "user_id": user.id,
        "email": user.email,
        "phone": user.phone,
        "points": user.points
    }


@router.post("/add_points/{user_id}")
def add_points(user_id: int, data: AddPointsRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")

    user.points += data.points
    db.commit()
    db.refresh(user)

    return {
        "message": f"{data.points} points ajoutés",
        "total_points": user.points
    }


@router.put("/update_profile/{user_id}")
def update_profile(user_id: int, data: UpdateProfileRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")

    if data.email:
        user.email = data.email
    if data.phone:
        user.phone = data.phone
    if data.password:
        user.password = data.password

    db.commit()
    db.refresh(user)

    return {"message": "Profil mis à jour"}


@router.post("/withdraw/{user_id}")
def withdraw_points(user_id: int, request: WithdrawRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")

    if user.points < request.points_to_withdraw:
        raise HTTPException(status_code=400, detail="Pas assez de points pour ce retrait")

    # Déduire les points
    user.points -= request.points_to_withdraw
    db.commit()
    db.refresh(user)

    # Ici, tu peux ajouter une logique pour enregistrer le retrait dans une table "Withdrawals"
    return {
        "message": f"{request.points_to_withdraw} points retirés",
        "remaining_points": user.points
    }