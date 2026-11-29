import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Product, Admin
from app.schemas import ProductResponse, ProductCreate, ProductUpdate
from app.auth.admin_auth import get_current_admin
from app.config import Config

router = APIRouter(prefix="/api/products", tags=["products"])

@router.get("/", response_model=List[ProductResponse])
def get_products(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Product)
    
    if search:
        query = query.filter(Product.name.contains(search))
    
    products = query.filter(Product.is_active == True).offset(skip).limit(limit).all()
    return products

@router.get("/admin/all", response_model=List[ProductResponse])
def get_all_products_admin(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    products = db.query(Product).offset(skip).limit(limit).all()
    return products

@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    name: str = Form(...),
    description: str = Form(None),
    price: float = Form(...),
    stock: int = Form(0),
    category: str = Form(None),
    subcategory: str = Form(None),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    if not image.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    file_extension = image.filename.split('.')[-1]
    file_name = f"{name.replace(' ', '_')}_{os.urandom(8).hex()}.{file_extension}"
    file_path = os.path.join(Config.UPLOAD_DIR, file_name)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)
    
    db_product = Product(
        name=name,
        description=description,
        price=price,
        stock=stock,
        category=category,
        subcategory=subcategory,
        image_path=f"/uploads/{file_name}",
        is_active=True
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    
    return db_product

@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    name: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    price: Optional[float] = Form(None),
    stock: Optional[int] = Form(None),
    category: Optional[str] = Form(None),
    subcategory: Optional[str] = Form(None),
    is_active: Optional[bool] = Form(None),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    if name:
        product.name = name
    if description:
        product.description = description
    if price:
        product.price = price
    if stock is not None:
        product.stock = stock
    if category:
        product.category = category
    if subcategory:
        product.subcategory = subcategory
    if is_active is not None:
        product.is_active = is_active
    
    if image:
        if product.image_path:
            old_path = product.image_path.replace('/uploads/', '')
            old_full_path = os.path.join(Config.UPLOAD_DIR, old_path)
            if os.path.exists(old_full_path):
                os.remove(old_full_path)
        
        file_extension = image.filename.split('.')[-1]
        file_name = f"{product.name.replace(' ', '_')}_{os.urandom(8).hex()}.{file_extension}"
        file_path = os.path.join(Config.UPLOAD_DIR, file_name)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        
        product.image_path = f"/uploads/{file_name}"
    
    db.commit()
    db.refresh(product)
    
    return product

@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    if product.image_path:
        image_path = product.image_path.replace('/uploads/', '')
        full_path = os.path.join(Config.UPLOAD_DIR, image_path)
        if os.path.exists(full_path):
            os.remove(full_path)
    
    db.delete(product)
    db.commit()
    
    return None