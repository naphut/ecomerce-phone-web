from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import os
import uuid

from app.database import get_db
from app.models import CarouselSlide, HomeCategory
from app.schemas import CarouselSlideCreate, CarouselSlideUpdate, CarouselSlideResponse, HomeCategoryCreate, HomeCategoryUpdate, HomeCategoryResponse
from app.auth.admin_auth import get_current_admin
from app.config import Config

router = APIRouter(prefix="/api/home", tags=["home"])

# ==================== Carousel Slides ====================
@router.get("/carousel", response_model=List[CarouselSlideResponse])
def get_carousel_slides(db: Session = Depends(get_db)):
    slides = db.query(CarouselSlide).filter(CarouselSlide.is_active == True).order_by(CarouselSlide.order).all()
    return slides

@router.get("/carousel/all", response_model=List[CarouselSlideResponse])
def get_all_carousel_slides(db: Session = Depends(get_db), current_admin = Depends(get_current_admin)):
    slides = db.query(CarouselSlide).order_by(CarouselSlide.order).all()
    return slides

@router.post("/carousel", response_model=CarouselSlideResponse)
def create_carousel_slide(
    slide: CarouselSlideCreate, 
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    db_slide = CarouselSlide(**slide.dict())
    db.add(db_slide)
    db.commit()
    db.refresh(db_slide)
    return db_slide

@router.put("/carousel/{slide_id}", response_model=CarouselSlideResponse)
def update_carousel_slide(
    slide_id: int,
    slide_update: CarouselSlideUpdate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    db_slide = db.query(CarouselSlide).filter(CarouselSlide.id == slide_id).first()
    if not db_slide:
        raise HTTPException(status_code=404, detail="Carousel slide not found")
    
    update_data = slide_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_slide, field, value)
    
    db.commit()
    db.refresh(db_slide)
    return db_slide

@router.delete("/carousel/{slide_id}")
def delete_carousel_slide(
    slide_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    db_slide = db.query(CarouselSlide).filter(CarouselSlide.id == slide_id).first()
    if not db_slide:
        raise HTTPException(status_code=404, detail="Carousel slide not found")
    
    db.delete(db_slide)
    db.commit()
    return {"message": "Carousel slide deleted successfully"}

# ==================== Home Categories ====================
@router.get("/categories", response_model=List[HomeCategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    categories = db.query(HomeCategory).filter(HomeCategory.is_active == True).order_by(HomeCategory.order).all()
    return categories

@router.get("/categories/all", response_model=List[HomeCategoryResponse])
def get_all_categories(db: Session = Depends(get_db), current_admin = Depends(get_current_admin)):
    categories = db.query(HomeCategory).order_by(HomeCategory.order).all()
    return categories

@router.post("/categories", response_model=HomeCategoryResponse)
def create_category(
    category: HomeCategoryCreate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    db_category = HomeCategory(**category.dict())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

@router.put("/categories/{category_id}", response_model=HomeCategoryResponse)
def update_category(
    category_id: int,
    category_update: HomeCategoryUpdate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    db_category = db.query(HomeCategory).filter(HomeCategory.id == category_id).first()
    if not db_category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    update_data = category_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_category, field, value)
    
    db.commit()
    db.refresh(db_category)
    return db_category

@router.delete("/categories/{category_id}")
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    db_category = db.query(HomeCategory).filter(HomeCategory.id == category_id).first()
    if not db_category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    db.delete(db_category)
    db.commit()
    return {"message": "Category deleted successfully"}

# ==================== File Upload ====================
@router.post("/upload")
async def upload_image(
    file: UploadFile = File(...),
    current_admin = Depends(get_current_admin)
):
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    file_extension = file.filename.split('.')[-1]
    unique_filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(Config.UPLOAD_DIR, unique_filename)
    
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    return {"filename": f"/uploads/{unique_filename}"}