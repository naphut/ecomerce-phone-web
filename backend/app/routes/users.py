from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import User, Admin
from app.schemas import UserResponse
from app.auth.admin_auth import get_current_admin
from app.auth.user_auth import get_current_user
from app.auth.jwt_handler import verify_password, get_password_hash
import os
import uuid

router = APIRouter(prefix="/api/users", tags=["users"])

@router.get("/", response_model=List[UserResponse])
def get_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    users = db.query(User).offset(skip).limit(limit).all()
    return users

@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.put("/admin/change-password")
def change_admin_password(
    password_data: dict,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Change admin password"""
    current_password = password_data.get('current_password')
    new_password = password_data.get('new_password')
    
    if not current_password or not new_password:
        raise HTTPException(status_code=400, detail="Current password and new password are required")
    
    # Verify current password
    if not verify_password(current_password, current_admin.password_hash):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    
    # Update password
    current_admin.password_hash = get_password_hash(new_password)
    db.commit()
    
    return {"message": "Password changed successfully"}

@router.put("/admin/profile")
async def update_admin_profile(
    name: Optional[str] = Form(None),
    email: Optional[str] = Form(None),
    phone: Optional[str] = Form(None),
    avatar: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Update current admin profile"""
    admin = db.query(Admin).filter(Admin.id == current_admin.id).first()
    if not admin:
        raise HTTPException(status_code=404, detail="Admin not found")
    
    # Update text fields
    if name is not None:
        admin.name = name
    if email is not None:
        admin.email = email
    if phone is not None:
        admin.phone = phone
    
    # Handle avatar upload
    if avatar:
        # Create uploads directory if it doesn't exist
        uploads_dir = "uploads/avatars"
        os.makedirs(uploads_dir, exist_ok=True)
        
        # Generate unique filename
        file_extension = avatar.filename.split(".")[-1] if "." in avatar.filename else "jpg"
        unique_filename = f"admin_{admin.id}_{uuid.uuid4().hex[:8]}.{file_extension}"
        file_path = os.path.join(uploads_dir, unique_filename)
        
        # Save file
        with open(file_path, "wb") as buffer:
            content = await avatar.read()
            buffer.write(content)
        
        # Update admin avatar path (relative to uploads directory)
        admin.avatar = f"/uploads/avatars/{unique_filename}"
    
    db.commit()
    db.refresh(admin)
    
    return {
        "id": admin.id,
        "name": admin.name,
        "email": admin.email,
        "phone": admin.phone,
        "avatar": admin.avatar,
        "role": "Admin",
        "created_at": admin.created_at
    }

@router.get("/admin/profile")
def get_admin_profile(
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Get current admin profile"""
    return {
        "id": current_admin.id,
        "name": current_admin.name,
        "email": current_admin.email,
        "phone": getattr(current_admin, 'phone', None),
        "avatar": current_admin.avatar,
        "role": "Admin",
        "created_at": current_admin.created_at
    }

@router.get("/profile")
def get_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get current user profile"""
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "phone": current_user.phone,
        "address": current_user.address,
        "city": current_user.city,
        "country": current_user.country,
        "role": current_user.role,
        "is_active": current_user.is_active,
        "created_at": current_user.created_at
    }

@router.put("/profile")
def update_profile(
    profile_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    user = db.query(User).filter(User.id == current_user.id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    allowed_fields = ['name', 'phone', 'address', 'city', 'country']
    for field in allowed_fields:
        if field in profile_data:
            setattr(user, field, profile_data[field])
    
    db.commit()
    db.refresh(user)
    
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "address": user.address,
        "city": user.city,
        "country": user.country,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": user.created_at
    }

@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.delete(user)
    db.commit()
    
    return {"message": "User deleted successfully"}