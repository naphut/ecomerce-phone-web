#!/usr/bin/env python3

import sqlite3
from sqlalchemy.orm import sessionmaker, joinedload
from app.database import engine, Base
from app.models import Order, OrderItem, Product, User

# Create session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
db = SessionLocal()

print("=== DEBUGGING ORDER DATA ===")

# Check all orders
print("\n1. All Orders:")
orders = db.query(Order).all()
for order in orders:
    print(f"Order ID: {order.id}, Order ID: {order.order_id}, Status: {order.status}")
    print(f"  Items count: {len(order.items) if order.items else 0}")
    
    if order.items:
        for item in order.items:
            print(f"  Item ID: {item.id}, Product ID: {item.product_id}")
            print(f"    Product Name: {item.product.name if item.product else 'NO PRODUCT'}")
            print(f"    Product Image: {item.product.image_path if item.product else 'NO IMAGE'}")
            print(f"    Item Data: {{'product_name': '{item.product.name if item.product else None}', 'image_path': '{item.product.image_path if item.product else None}'}}")
    print()

# Check all products with images
print("\n2. Products with Images:")
products = db.query(Product).filter(Product.image_path.isnot(None)).all()
for product in products:
    print(f"Product ID: {product.id}, Name: {product.name}, Image: {product.image_path}")

# Check order items without products
print("\n3. Order Items without Products:")
orphan_items = db.query(OrderItem).outerjoin(Product, OrderItem.product_id == Product.id).filter(Product.id.is_(None)).all()
for item in orphan_items:
    print(f"Item ID: {item.id}, Order ID: {item.order_id}, Product ID: {item.product_id} (MISSING)")

db.close()
print("\n=== DEBUG COMPLETE ===")
