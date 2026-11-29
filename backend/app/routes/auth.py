from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Admin, User
from app.schemas import AdminLogin, AdminResponse, Token, AdminCreate, UserCreate, UserResponse
from app.auth.jwt_handler import verify_password, create_access_token, get_password_hash
from app.auth.admin_auth import get_current_admin
from app.auth.user_auth import get_current_user

router = APIRouter(prefix="/api/auth", tags=["authentication"])

# Admin endpoints
@router.post("/admin/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register_admin(admin_create: AdminCreate, db: Session = Depends(get_db)):
    existing_admin = db.query(Admin).filter(Admin.email == admin_create.email).first()
    if existing_admin:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = get_password_hash(admin_create.password)
    new_admin = Admin(
        email=admin_create.email,
        password_hash=hashed_password,
        name=admin_create.name
    )
    
    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)
    
    access_token = create_access_token(data={"sub": new_admin.email, "role": "admin"})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": new_admin.id,
            "email": new_admin.email,
            "name": new_admin.name
        }
    }

@router.post("/admin/login", response_model=Token)
def login_admin(admin_login: AdminLogin, db: Session = Depends(get_db)):
    admin = db.query(Admin).filter(Admin.email == admin_login.email).first()
    
    if not admin or not verify_password(admin_login.password, admin.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    
    access_token = create_access_token(data={"sub": admin.email, "user_id": admin.id, "role": "admin"})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": admin.id,
            "email": admin.email,
            "name": admin.name
        }
    }

@router.get("/admin/me", response_model=AdminResponse)
def get_current_admin_info(current_admin: Admin = Depends(get_current_admin)):
    return current_admin

# User endpoints
@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register_user(user_create: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user_create.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = get_password_hash(user_create.password)
    new_user = User(
        name=user_create.name,
        email=user_create.email,
        password_hash=hashed_password,
        phone=user_create.phone,
        address=user_create.address,
        city=user_create.city,
        country=user_create.country,
        role="user",
        is_active=True
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    access_token = create_access_token(data={
        "sub": new_user.email, 
        "user_id": new_user.id, 
        "role": "user"
    })
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": new_user.id,
            "email": new_user.email,
            "name": new_user.name
        }
    }

@router.post("/login", response_model=Token)
def login_user(user_login: AdminLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_login.email).first()
    
    if not user or not verify_password(user_login.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is deactivated",
        )
    
    access_token = create_access_token(data={
        "sub": user.email, 
        "user_id": user.id, 
        "role": "user"
    })
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name
        }
    }

@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    return current_user