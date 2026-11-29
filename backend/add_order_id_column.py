#!/usr/bin/env python3
"""
Migration script to add order_id column to orders table
and populate existing orders with unique IDs.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, SessionLocal, Base
from app.models import Order
import sqlalchemy as sa
from app.routes.orders import generate_unique_order_id

def add_order_id_column():
    """Add order_id column to orders table if it doesn't exist"""
    with engine.connect() as conn:
        # Check if column already exists
        inspector = sa.inspect(engine)
        columns = inspector.get_columns('orders')
        column_names = [col['name'] for col in columns]
        
        if 'order_id' not in column_names:
            print('Adding order_id column to orders table...')
            conn.execute(sa.text('ALTER TABLE orders ADD COLUMN order_id VARCHAR(20)'))
            conn.commit()
            print('Column added successfully')
        else:
            print('order_id column already exists')

def populate_existing_orders():
    """Populate existing orders with unique order IDs"""
    db = SessionLocal()
    try:
        # Find orders without order_id
        orders_without_id = db.query(Order).filter(Order.order_id.is_(None)).all()
        print(f'Found {len(orders_without_id)} orders without order_id')
        
        for order in orders_without_id:
            unique_id = generate_unique_order_id(db)
            order.order_id = unique_id
            print(f'Updated order {order.id} with order_id: {unique_id}')
        
        db.commit()
        print('All existing orders updated with unique order IDs')
        
    except Exception as e:
        print(f'Error updating orders: {e}')
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("Starting order ID migration...")
    add_order_id_column()
    populate_existing_orders()
    print("Migration completed!")
