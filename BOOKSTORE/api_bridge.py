from __future__ import annotations

import base64
import json
import os
import sys
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from database.database_manager import DatabaseManager
from services.auth_service import AuthService
from services.cart_service import CartService
from services.order_service import OrderService
from services.product_service import ProductService


def handle_action(action: str, payload: dict) -> dict:
    db = DatabaseManager()
    auth = AuthService(db)
    products = ProductService(db)
    cart_svc = CartService(db, products)
    orders = OrderService(db, cart_svc)

    if action == "bootstrap":
        return {
            "categories": [c.to_dict() for c in products.get_all_categories()],
            "products": [p.to_dict() for p in products.list_products(sort_by="terlaris")],
        }

    if action == "login":
        user = auth.login(payload.get("email", ""), payload.get("password", ""))
        user_dict = user.to_dict()
        user_dict["permissions"] = user.get_role_permissions()
        user_dict["dashboard_title"] = user.get_dashboard_title()
        return {"user": user_dict}

    if action == "register":
        user = auth.register_customer(
            full_name=payload.get("full_name", ""),
            email=payload.get("email", ""),
            password=payload.get("password", ""),
            confirm_password=payload.get("confirm_password", ""),
            phone=payload.get("phone", ""),
            address=payload.get("address", ""),
        )
        user_dict = user.to_dict()
        user_dict["permissions"] = user.get_role_permissions()
        user_dict["dashboard_title"] = user.get_dashboard_title()
        return {"user": user_dict}

    if action == "update_profile":
        user = auth.update_profile(
            user_id=int(payload["user_id"]),
            full_name=payload.get("full_name", ""),
            phone=payload.get("phone", ""),
            address=payload.get("address", ""),
        )
        return {"user": user.to_dict()}

    if action == "list_products":
        prods = products.list_products(
            search_query=payload.get("search", ""),
            category_id=payload.get("category_id"),
            min_price=payload.get("min_price"),
            max_price=payload.get("max_price"),
            sort_by=payload.get("sort_by", "terlaris"),
            only_discounted=bool(payload.get("only_discounted", False)),
            only_featured=bool(payload.get("only_featured", False)),
        )
        return {"products": [p.to_dict() for p in prods]}

    if action == "save_uploaded_image":
        data_url = payload.get("data_url", "")
        filename = payload.get("filename", "upload.png")
        if "," not in data_url:
            raise ValueError("Format gambar tidak valid.")
        header, b64_data = data_url.split(",", 1)
        ext = ".png"
        if "jpeg" in header or "jpg" in header or filename.lower().endswith((".jpg", ".jpeg")):
            ext = ".jpg"
        elif "webp" in header or filename.lower().endswith(".webp"):
            ext = ".webp"
        safe_name = f"upload_{int(time.time() * 1000)}{ext}"
        rel_path = f"assets/products/{safe_name}"
        abs_path = os.path.join(BASE_DIR, "assets", "products", safe_name)
        os.makedirs(os.path.dirname(abs_path), exist_ok=True)
        raw_bytes = base64.b64decode(b64_data)
        with open(abs_path, "wb") as f:
            f.write(raw_bytes)
        public_copy = os.path.join(os.path.dirname(BASE_DIR), "public", "assets", "products", safe_name)
        os.makedirs(os.path.dirname(public_copy), exist_ok=True)
        with open(public_copy, "wb") as f:
            f.write(raw_bytes)
        return {"image_path": rel_path}

    if action == "create_product":
        prod = products.create_product(
            name=payload["name"],
            category_id=int(payload["category_id"]),
            author_or_brand=payload["author_or_brand"],
            description=payload["description"],
            price=int(payload["price"]),
            discount_percent=int(payload.get("discount_percent", 0)),
            stock=int(payload.get("stock", 0)),
            image_path=payload.get("image_path", ""),
            is_book=bool(payload.get("is_book", True)),
            isbn=payload.get("isbn", ""),
            publisher=payload.get("publisher", ""),
            pages=int(payload.get("pages", 0) or 0),
            published_date=payload.get("published_date", "2026-12-01"),
            dimensions=payload.get("dimensions", ""),
            weight_grams=int(payload.get("weight_grams", 0) or 0),
            book_format=payload.get("book_format", ""),
            is_featured=bool(payload.get("is_featured", False)),
        )
        return {"product": prod.to_dict()}

    if action == "update_product":
        prod = products.update_product(
            product_id=int(payload["id"]),
            name=payload["name"],
            category_id=int(payload["category_id"]),
            author_or_brand=payload["author_or_brand"],
            description=payload["description"],
            price=int(payload["price"]),
            discount_percent=int(payload.get("discount_percent", 0)),
            stock=int(payload.get("stock", 0)),
            image_path=payload.get("image_path", ""),
            is_book=bool(payload.get("is_book", True)),
            isbn=payload.get("isbn", ""),
            publisher=payload.get("publisher", ""),
            pages=int(payload.get("pages", 0) or 0),
            published_date=payload.get("published_date", ""),
            dimensions=payload.get("dimensions", ""),
            weight_grams=int(payload.get("weight_grams", 0) or 0),
            book_format=payload.get("book_format", ""),
            is_featured=bool(payload.get("is_featured", False)),
        )
        return {"product": prod.to_dict()}

    if action == "update_stock_pricing":
        prod = products.update_stock_and_pricing(
            product_id=int(payload["id"]),
            stock=int(payload["stock"]),
            price=int(payload["price"]),
            discount_percent=int(payload.get("discount_percent", 0)),
        )
        return {"product": prod.to_dict()}

    if action == "delete_product":
        products.delete_product(int(payload["id"]))
        return {"deleted": True}

    if action == "create_category":
        cat = products.create_category(
            name=payload["name"],
            description=payload.get("description", ""),
            is_book_category=bool(payload.get("is_book_category", True)),
        )
        return {"category": cat.to_dict()}

    if action == "update_category":
        cat = products.update_category(
            category_id=int(payload["id"]),
            name=payload["name"],
            description=payload.get("description", ""),
            is_book_category=bool(payload.get("is_book_category", True)),
        )
        return {"category": cat.to_dict()}

    if action == "delete_category":
        products.delete_category(int(payload["id"]))
        return {"deleted": True}

    if action == "get_cart":
        cart = cart_svc.get_cart(int(payload["user_id"]))
        return {
            "items": [
                {
                    **item.to_dict(),
                    "product": item.product.to_dict(),
                    "discount_savings": item.discount_savings,
                }
                for item in cart.items
            ],
            "total_items": cart.total_items,
            "original_subtotal": cart.original_subtotal,
            "total_discount": cart.total_discount,
            "subtotal": cart.subtotal,
        }

    if action == "add_to_cart":
        cart_svc.add_to_cart(
            int(payload["user_id"]),
            int(payload["product_id"]),
            int(payload.get("quantity", 1)),
        )
        return handle_action("get_cart", {"user_id": payload["user_id"]})

    if action == "update_cart_qty":
        cart_svc.update_quantity(
            int(payload["user_id"]),
            int(payload["product_id"]),
            int(payload["quantity"]),
        )
        return handle_action("get_cart", {"user_id": payload["user_id"]})

    if action == "remove_cart_item":
        cart_svc.remove_item(int(payload["user_id"]), int(payload["product_id"]))
        return handle_action("get_cart", {"user_id": payload["user_id"]})

    if action == "checkout":
        order = orders.checkout(
            user_id=int(payload["user_id"]),
            customer_name=payload["customer_name"],
            shipping_address=payload.get("shipping_address", ""),
            shipping_method_code=payload.get("shipping_method", "delivery"),
            payment_method=payload["payment_method"],
        )
        return {"order": order.to_dict()}

    if action == "user_orders":
        user_orders = orders.get_orders_for_user(int(payload["user_id"]))
        return {"orders": [o.to_dict() for o in user_orders]}

    if action == "admin_overview":
        customers = auth.list_customers()
        cust_list = []
        for c in customers:
            d = c.to_dict()
            d["orders_count"] = len(orders.get_orders_for_user(c.id))
            cust_list.append(d)
        return {
            "summary": orders.get_sales_summary(),
            "orders": [o.to_dict() for o in orders.get_all_orders()],
            "customers": cust_list,
            "categories": [c.to_dict() for c in products.get_all_categories()],
            "products": [p.to_dict() for p in products.list_products(sort_by="terbaru")],
        }

    if action == "update_order_status":
        updated = orders.update_order_status(int(payload["order_id"]), payload["status"])
        return {"order": updated.to_dict()}

    raise ValueError(f"Aksi tidak dikenal: {action}")


if __name__ == "__main__":
    raw_input = sys.stdin.read().strip()
    req = json.loads(raw_input) if raw_input else {}
    try:
        result = handle_action(req.get("action", ""), req.get("payload", {}))
        print(json.dumps({"ok": True, "data": result}))
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
