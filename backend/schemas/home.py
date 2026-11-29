from pydantic import BaseModel
from typing import Optional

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
    
    class Config:
        from_attributes = True

class CategoryBase(BaseModel):
    name: str
    image: Optional[str] = None
    link: Optional[str] = None
    count: int = 0
    color: Optional[str] = None
    icon: Optional[str] = None
    is_active: bool = True
    order: int = 0

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    image: Optional[str] = None
    link: Optional[str] = None
    count: Optional[int] = None
    color: Optional[str] = None
    icon: Optional[str] = None
    is_active: Optional[bool] = None
    order: Optional[int] = None

class CategoryResponse(CategoryBase):
    id: int
    
    class Config:
        from_attributes = True
