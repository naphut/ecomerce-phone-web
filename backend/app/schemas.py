from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# User schemas
class UserBase(BaseModel):
    name: Optional[str] = None
    email: EmailStr
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None

class UserResponse(UserBase):
    id: int
    role: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Admin schemas
class AdminBase(BaseModel):
    email: EmailStr
    name: Optional[str] = None

class AdminCreate(AdminBase):
    password: str

class AdminResponse(AdminBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Auth schemas
class Token(BaseModel):
    access_token: str
    token_type: str
    user: Optional[dict] = None

class TokenData(BaseModel):
    email: Optional[str] = None

class AdminLogin(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

# Product schemas
class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    category: Optional[str] = None
    stock_quantity: int = 0
    is_active: bool = True
    image_path: Optional[str] = None

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    category: Optional[str] = None
    stock_quantity: Optional[int] = None
    is_active: Optional[bool] = None
    image_path: Optional[str] = None

class ProductResponse(ProductBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Order schemas
class OrderItemBase(BaseModel):
    product_id: int
    quantity: int
    price: float

class OrderItemCreate(OrderItemBase):
    pass

class OrderItemResponse(OrderItemBase):
    id: int
    order_id: int
    product_name: Optional[str] = None
    image_path: Optional[str] = None
    
    class Config:
        from_attributes = True

class OrderBase(BaseModel):
    user_id: int
    total: float
    status: str = "pending"
    payment_method: Optional[str] = None
    shipping_address: Optional[str] = None
    tracking_carrier: Optional[str] = None
    tracking_number: Optional[str] = None
    estimated_delivery: Optional[datetime] = None

class OrderCreate(BaseModel):
    items: List[OrderItemCreate]
    payment_method: Optional[str] = None
    shipping_address: Optional[str] = None

class OrderUpdate(BaseModel):
    status: Optional[str] = None

class ShippingUpdate(BaseModel):
    tracking_carrier: Optional[str] = None
    tracking_number: Optional[str] = None
    estimated_delivery: Optional[str] = None

class OrderResponse(OrderBase):
    id: int
    order_id: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    items: List[OrderItemResponse] = []
    user_name: Optional[str] = None
    user_email: Optional[str] = None
    user_phone: Optional[str] = None
    
    class Config:
        from_attributes = True

# Home page schemas
class CarouselSlideBase(BaseModel):
    title: str
    subtitle: Optional[str] = None
    button_text: Optional[str] = None
    button_link: Optional[str] = None
    image: Optional[str] = None
    bg_gradient: Optional[str] = None
    discount: Optional[str] = None
    is_active: bool = True
    order: int = 0

class CarouselSlideCreate(CarouselSlideBase):
    pass

class CarouselSlideUpdate(BaseModel):
    title: Optional[str] = None
    subtitle: Optional[str] = None
    button_text: Optional[str] = None
    button_link: Optional[str] = None
    image: Optional[str] = None
    bg_gradient: Optional[str] = None
    discount: Optional[str] = None
    is_active: Optional[bool] = None
    order: Optional[int] = None

class CarouselSlideResponse(CarouselSlideBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class HomeCategoryBase(BaseModel):
    name: str
    image: Optional[str] = None
    link: Optional[str] = None
    count: Optional[int] = 0
    color: Optional[str] = None
    icon: Optional[str] = None
    is_active: bool = True
    order: int = 0

class HomeCategoryCreate(HomeCategoryBase):
    pass

class HomeCategoryUpdate(BaseModel):
    name: Optional[str] = None
    image: Optional[str] = None
    link: Optional[str] = None
    count: Optional[int] = None
    color: Optional[str] = None
    icon: Optional[str] = None
    is_active: Optional[bool] = None
    order: Optional[int] = None

class HomeCategoryResponse(HomeCategoryBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True
