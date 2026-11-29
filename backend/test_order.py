#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import sessionmaker, joinedload
from app.database import engine, Base
from app.models import Order, OrderItem, Product, User

# Create session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
db = SessionLocal()

print("=== TESTING ORDER QUERY ===")

# Test the exact same query as the API
order_id = 12
order = db.query(Order).options(
    joinedload(Order.user),
    joinedload(Order.items).joinedload(OrderItem.product)
).filter(Order.id == order_id).first()

if order:
    print(f"Found Order: {order.order_id}")
    print(f"Items count: {len(order.items)}")
    
    for i, item in enumerate(order.items):
        print(f"\nItem {i+1}:")
        print(f"  ID: {item.id}")
        print(f"  Product ID: {item.product_id}")
        print(f"  Product object: {item.product}")
        print(f"  Product name: {item.product.name if item.product else 'NULL'}")
        print(f"  Product image: {item.product.image_path if item.product else 'NULL'}")
        
        # Test the format_order_response logic
        formatted_item = {
            "product_name": item.product.name if item.product else f"Product #{item.product_id}",
            "image_path": item.product.image_path if item.product else None
        }
        print(f"  Formatted: {formatted_item}")
else:
    print("Order not found")

db.close()
print("\n=== TEST COMPLETE ===")
