#!/usr/bin/env python3
"""
Test script to verify order ID generation
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.routes.orders import generate_unique_order_id

def test_order_id_generation():
    """Test the order ID generation function"""
    db = SessionLocal()
    try:
        print("Testing order ID generation...")
        
        # Generate 5 unique order IDs
        for i in range(5):
            order_id = generate_unique_order_id(db)
            print(f"Generated order ID {i+1}: {order_id}")
            
            # Verify format
            if len(order_id) >= 8 and len(order_id) <= 12:
                print(f"✓ Length OK: {len(order_id)} characters")
            else:
                print(f"✗ Length error: {len(order_id)} characters")
            
            # Verify prefix
            if order_id.startswith("ORD-"):
                print("✓ Prefix OK")
            else:
                print("✗ Prefix error")
            
            # Verify only uppercase letters (and dash)
            suffix = order_id.split('-')[1]
            if suffix.isalpha() and suffix.isupper():
                print("✓ Character format OK")
            else:
                print("✗ Character format error")
            
            print("-" * 30)
        
        print("Order ID generation test completed!")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    test_order_id_generation()
