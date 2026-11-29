from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
import random
import string
from app.database import get_db
from app.models import Order, OrderItem, User, Product
from app.schemas import OrderResponse, OrderCreate, OrderUpdate, ShippingUpdate
from app.auth.admin_auth import get_current_admin
from app.auth.user_auth import get_current_user
from datetime import datetime

router = APIRouter(prefix="/api/orders", tags=["orders"])

# ==================== Utility Functions ====================

def generate_unique_order_id(db: Session, prefix: str = "ORD") -> str:
    """
    Generate a unique order ID with only uppercase letters and prefix.
    
    Args:
        db: Database session
        prefix: Order ID prefix (default: "ORD")
    
    Returns:
        Unique order ID string (e.g., "ORD-ABXKLP")
    """
    # Characters to avoid: I, O (can be confused with 1, 0)
    safe_chars = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    
    max_attempts = 100
    for attempt in range(max_attempts):
        # Generate random suffix (6-8 characters for total length of 8-12 including prefix and dash)
        suffix_length = random.randint(6, 8)
        random_suffix = ''.join(random.choices(safe_chars, k=suffix_length))
        
        order_id = f"{prefix}-{random_suffix}"
        
        # Check if order ID already exists
        existing_order = db.query(Order).filter(Order.order_id == order_id).first()
        if not existing_order:
            return order_id
    
    # Fallback if all attempts fail (very unlikely)
    raise Exception("Failed to generate unique order ID after maximum attempts")

# ==================== Admin Endpoints ====================
@router.get("/admin/all")
def get_all_orders_admin(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    query = db.query(Order).options(
        joinedload(Order.user),
        joinedload(Order.items).joinedload(OrderItem.product)
    )
    
    orders = query.order_by(Order.created_at.desc()).offset(skip).limit(limit).all()
    
    result = []
    for order in orders:
        order_dict = {
            "id": order.id,
            "order_id": order.order_id,
            "user_id": order.user_id,
            "user_name": order.user.name if order.user else None,
            "user_email": order.user.email if order.user else None,
            "total": order.total,
            "status": order.status,
            "payment_method": order.payment_method,
            "shipping_address": order.shipping_address,
            "tracking_carrier": order.tracking_carrier,
            "tracking_number": order.tracking_number,
            "estimated_delivery": order.estimated_delivery,
            "created_at": order.created_at,
            "updated_at": order.updated_at,
            "items": []
        }
        
        for item in order.items:
            order_dict["items"].append({
                "id": item.id,
                "order_id": item.order_id,
                "product_id": item.product_id,
                "quantity": item.quantity,
                "price": item.price,
                "product_name": item.product.name if item.product else f"Product #{item.product_id}",
                "image_path": item.product.image_path if item.product else None
            })
        
        result.append(order_dict)
    
    return result

@router.get("/my-orders")
def get_my_orders(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Order).options(
        joinedload(Order.user),
        joinedload(Order.items).joinedload(OrderItem.product)
    ).filter(Order.user_id == current_user.id)
    
    if status:
        query = query.filter(Order.status == status)
    
    orders = query.order_by(Order.created_at.desc()).offset(skip).limit(limit).all()
    
    result = []
    for order in orders:
        order_dict = {
            "id": order.id,
            "order_id": order.order_id,
            "user_id": order.user_id,
            "user_name": order.user.name if order.user else None,
            "user_email": order.user.email if order.user else None,
            "total": order.total,
            "status": order.status,
            "payment_method": order.payment_method,
            "shipping_address": order.shipping_address,
            "tracking_carrier": order.tracking_carrier,
            "tracking_number": order.tracking_number,
            "estimated_delivery": order.estimated_delivery,
            "created_at": order.created_at,
            "updated_at": order.updated_at,
            "items": []
        }
        
        for item in order.items:
            order_dict["items"].append({
                "id": item.id,
                "order_id": item.order_id,
                "product_id": item.product_id,
                "quantity": item.quantity,
                "price": item.price,
                "product_name": item.product.name if item.product else f"Product #{item.product_id}",
                "image_path": item.product.image_path if item.product else None
            })
        
        result.append(order_dict)
    
    return result

@router.get("/my-orders/{order_id}", response_model=OrderResponse)
def get_my_order_by_id(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).options(
        joinedload(Order.user),
        joinedload(Order.items).joinedload(OrderItem.product)
    ).filter(Order.id == order_id, Order.user_id == current_user.id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return format_order_response(order)

@router.get("/track-order/{order_id}")
def track_order_by_id(
    order_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Try to find by order_id first (ORD-XXXXXX format)
    order = db.query(Order).options(
        joinedload(Order.user),
        joinedload(Order.items).joinedload(OrderItem.product)
    ).filter(Order.order_id == order_id, Order.user_id == current_user.id).first()
    
    # If not found, try by numeric ID (backward compatibility)
    if not order:
        try:
            numeric_id = int(order_id)
            order = db.query(Order).options(
                joinedload(Order.user),
                joinedload(Order.items).joinedload(OrderItem.product)
            ).filter(Order.id == numeric_id, Order.user_id == current_user.id).first()
        except ValueError:
            pass
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return format_order_response(order)

@router.get("/{order_id}")
def get_order_by_id(
    order_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    order = db.query(Order).options(
        joinedload(Order.user),
        joinedload(Order.items).joinedload(OrderItem.product)
    ).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return format_order_response(order)

@router.put("/{order_id}/status", response_model=OrderResponse)
def update_order_status(
    order_id: int,
    status_update: OrderUpdate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if status_update.status:
        order.status = status_update.status
        order.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(order)
    
    return get_order_by_id(order_id, db, current_admin)

# User order status update endpoint
@router.put("/my-orders/{order_id}/status", response_model=OrderResponse)
def update_my_order_status(
    order_id: int,
    status_update: OrderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(Order.id == order_id, Order.user_id == current_user.id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Users can only update to certain statuses
    allowed_statuses = ['cancelled', 'returned']
    if status_update.status not in allowed_statuses:
        raise HTTPException(
            status_code=400, 
            detail=f"Users can only update order status to: {', '.join(allowed_statuses)}"
        )
    
    if status_update.status:
        order.status = status_update.status
        order.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(order)
    
    return format_order_response(order)

@router.post("/{order_id}/tracking", response_model=OrderResponse)
def add_tracking_info(
    order_id: int,
    tracking_info: ShippingUpdate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Update tracking information
    if tracking_info.tracking_carrier is not None:
        order.tracking_carrier = tracking_info.tracking_carrier
    if tracking_info.tracking_number is not None:
        order.tracking_number = tracking_info.tracking_number
    
    if tracking_info.estimated_delivery:
        try:
            order.estimated_delivery = datetime.strptime(tracking_info.estimated_delivery, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    order.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(order)
    
    return get_order_by_id(order_id, db, current_admin)

# ==================== User Endpoints ====================
@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    total = 0
    order_items = []
    
    for item in order_data.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
        
        if not product.is_active:
            raise HTTPException(status_code=400, detail=f"Product {product.name} is not available")
        
        if product.stock < item.quantity:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for {product.name}")
        
        subtotal = product.price * item.quantity
        total += subtotal
        
        order_items.append({
            "product": product,
            "quantity": item.quantity,
            "price": product.price
        })
    
    # Generate unique order ID
    unique_order_id = generate_unique_order_id(db)
    
    order = Order(
        order_id=unique_order_id,
        user_id=current_user.id,
        total=total,
        status="pending",
        payment_method=order_data.payment_method or "cash_on_delivery",
        shipping_address=order_data.shipping_address or current_user.address,
        tracking_carrier=None,
        tracking_number=None,
        estimated_delivery=None
    )
    
    db.add(order)
    db.flush()
    
    for item_data in order_items:
        order_item = OrderItem(
            order_id=order.id,
            product_id=item_data["product"].id,
            quantity=item_data["quantity"],
            price=item_data["price"]
        )
        db.add(order_item)
        
        item_data["product"].stock -= item_data["quantity"]
    
    db.commit()
    db.refresh(order)
    
    # Reload order with product data
    order_with_products = db.query(Order).options(
        joinedload(Order.items).joinedload(OrderItem.product)
    ).filter(Order.id == order.id).first()
    
    return format_order_response(order_with_products)

@router.get("/test-order/{order_id}")
def test_order_data(order_id: int, db: Session = Depends(get_db)):
    """Test endpoint to check order data without authentication"""
    order = db.query(Order).options(
        joinedload(Order.user),
        joinedload(Order.items).joinedload(OrderItem.product)
    ).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return format_order_response(order)

def format_order_response(order):
    print(f"DEBUG: Formatting order {order.order_id}")
    order_dict = {
        "id": order.id,
        "order_id": order.order_id,
        "user_id": order.user_id,
        "user_name": order.user.name if order.user else None,
        "user_email": order.user.email if order.user else None,
        "user_phone": order.user.phone if order.user else None,
        "total": order.total,
        "status": order.status,
        "payment_method": order.payment_method,
        "shipping_address": order.shipping_address,
        "tracking_carrier": order.tracking_carrier,
        "tracking_number": order.tracking_number,
        "estimated_delivery": order.estimated_delivery,
        "created_at": order.created_at,
        "updated_at": order.updated_at,
        "items": []
    }
    
    for item in order.items:
        print(f"DEBUG: Processing item {item.id}, product: {item.product}")
        item_data = {
            "id": item.id,
            "order_id": item.order_id,
            "product_id": item.product_id,
            "quantity": item.quantity,
            "price": item.price,
            "product_name": item.product.name if item.product else f"Product #{item.product_id}",
            "image_path": item.product.image_path if item.product else None
        }
        print(f"DEBUG: Item data: {item_data}")
        order_dict["items"].append(item_data)
    
    print(f"DEBUG: Final order dict: {order_dict}")
    return order_dict