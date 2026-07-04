from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from database import restaurant_collection, user_collection

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===================== MODELS =====================

class RegisterUser(BaseModel):
    name: str
    phone: str
    email: str
    location: str        # ឈ្មោះអាសយដ្ឋាន (text)
    lat: Optional[float] = None   # coordinates ពី map
    lng: Optional[float] = None

class LoginUser(BaseModel):
    name: str
    phone: str

class AddressItem(BaseModel):
    label: str           # ឈ្មោះអាសយដ្ឋាន
    lat: Optional[float] = None
    lng: Optional[float] = None

class SaveAddressBody(BaseModel):
    phone: str
    address: AddressItem

class DeleteAddressBody(BaseModel):
    phone: str
    label: str           # ឈ្មោះអាសយដ្ឋានដែលត្រូវលុប

class OrderItem(BaseModel):
    itemNameKM: str
    itemNameEN: str
    qty: int
    price: float

class SaveOrderBody(BaseModel):
    phone: str
    shopNameKM: str
    shopNameEN: str
    total: float
    delivery_address: str
    items: List[OrderItem]

class ToggleFavoriteBody(BaseModel):
    phone: str
    shop_id: int

class UpdateUserBody(BaseModel):
    phone: str
    field: str           # "name" or "phone"
    new_value: str

# ===================== RESTAURANTS =====================

@app.get("/api/restaurants")
def get_restaurants():
    restaurants = list(restaurant_collection.find({}, {"_id": 0}))
    return restaurants

@app.get("/api/search")
def search_restaurants(q: str = ""):
    query = q.strip()
    if not query:
        return list(restaurant_collection.find({}, {"_id": 0}))
    search_filter = {
        "$or": [
            {"name": {"$regex": query, "$options": "i"}},
            {"category": {"$regex": query, "$options": "i"}},
            {"menu.item": {"$regex": query, "$options": "i"}}
        ]
    }
    return list(restaurant_collection.find(search_filter, {"_id": 0}))

# ===================== AUTH =====================

@app.post("/api/register")
def register(user: RegisterUser):
    existing = user_collection.find_one({"phone": user.phone})
    if existing:
        raise HTTPException(status_code=400, detail="លេខទូរស័ព្ទនេះត្រូវបានចុះឈ្មោះរួចហើយ!")

    # default address ពី map ពេល register
    default_address = {
        "label": "📍 " + user.location,
        "lat": user.lat,
        "lng": user.lng,
        "is_default": True
    }

    user_data = {
        "name": user.name,
        "phone": user.phone,
        "email": user.email,
        "addresses": [default_address],
        "favorites": [],
        "orders": []
    }
    user_collection.insert_one(user_data)
    return {"message": "Register Successful", "user": user.name}

@app.post("/api/login")
def login(user: LoginUser):
    db_user = user_collection.find_one(
        {"name": user.name, "phone": user.phone},
        {"_id": 0}
    )
    if not db_user:
        raise HTTPException(status_code=401, detail="ឈ្មោះ ឬលេខទូរស័ព្ទមិនត្រឹមត្រូវទេ!")

    # Return full user profile (addresses, favorites, orders)
    return {
        "message": "Login Successful",
        "user": db_user.get("name"),
        "email": db_user.get("email", ""),
        "addresses": db_user.get("addresses", []),
        "favorites": db_user.get("favorites", []),
        "orders": db_user.get("orders", [])
    }

# ===================== ADDRESSES =====================

@app.get("/api/addresses")
def get_addresses(phone: str):
    user = user_collection.find_one({"phone": phone}, {"_id": 0, "addresses": 1})
    if not user:
        raise HTTPException(status_code=404, detail="រកមិនឃើញ User!")
    return user.get("addresses", [])

@app.post("/api/addresses/add")
def add_address(body: SaveAddressBody):
    user = user_collection.find_one({"phone": body.phone})
    if not user:
        raise HTTPException(status_code=404, detail="រកមិនឃើញ User!")

    new_addr = {
        "label": body.address.label,
        "lat": body.address.lat,
        "lng": body.address.lng,
        "is_default": False
    }
    user_collection.update_one(
        {"phone": body.phone},
        {"$push": {"addresses": new_addr}}
    )
    # Return updated list
    updated = user_collection.find_one({"phone": body.phone}, {"_id": 0, "addresses": 1})
    return updated.get("addresses", [])

@app.post("/api/addresses/delete")
def delete_address(body: DeleteAddressBody):
    user = user_collection.find_one({"phone": body.phone})
    if not user:
        raise HTTPException(status_code=404, detail="រកមិនឃើញ User!")

    addrs = user.get("addresses", [])
    if len(addrs) <= 1:
        raise HTTPException(status_code=400, detail="ត្រូវតែរក្សាទុកអាសយដ្ឋានយ៉ាងហោចណាស់មួយ!")

    user_collection.update_one(
        {"phone": body.phone},
        {"$pull": {"addresses": {"label": body.label}}}
    )
    updated = user_collection.find_one({"phone": body.phone}, {"_id": 0, "addresses": 1})
    return updated.get("addresses", [])

# ===================== ORDERS =====================

@app.post("/api/orders/save")
def save_order(body: SaveOrderBody):
    user = user_collection.find_one({"phone": body.phone})
    if not user:
        raise HTTPException(status_code=404, detail="រកមិនឃើញ User!")

    from datetime import datetime
    order_data = {
        "id": int(datetime.now().timestamp() * 1000),
        "shopNameKM": body.shopNameKM,
        "shopNameEN": body.shopNameEN,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "total": body.total,
        "delivery_address": body.delivery_address,
        "items": [item.dict() for item in body.items]
    }
    user_collection.update_one(
        {"phone": body.phone},
        {"$push": {"orders": {"$each": [order_data], "$position": 0}}}
    )
    return {"message": "Order saved", "order": order_data}

@app.get("/api/orders")
def get_orders(phone: str):
    user = user_collection.find_one({"phone": phone}, {"_id": 0, "orders": 1})
    if not user:
        raise HTTPException(status_code=404, detail="រកមិនឃើញ User!")
    return user.get("orders", [])

# ===================== FAVORITES =====================

@app.post("/api/favorites/toggle")
def toggle_favorite(body: ToggleFavoriteBody):
    user = user_collection.find_one({"phone": body.phone})
    if not user:
        raise HTTPException(status_code=404, detail="រកមិនឃើញ User!")

    favs = user.get("favorites", [])
    if body.shop_id in favs:
        user_collection.update_one({"phone": body.phone}, {"$pull": {"favorites": body.shop_id}})
    else:
        user_collection.update_one({"phone": body.phone}, {"$push": {"favorites": body.shop_id}})

    updated = user_collection.find_one({"phone": body.phone}, {"_id": 0, "favorites": 1})
    return updated.get("favorites", [])

# ===================== USER UPDATE =====================

@app.post("/api/user/update")
def update_user(body: UpdateUserBody):
    user = user_collection.find_one({"phone": body.phone})
    if not user:
        raise HTTPException(status_code=404, detail="រកមិនឃើញ User!")

    if body.field == "name":
        user_collection.update_one({"phone": body.phone}, {"$set": {"name": body.new_value}})
    elif body.field == "phone":
        # ឆែកថាលេខថ្មីមិនមាននរណាប្រើ
        conflict = user_collection.find_one({"phone": body.new_value})
        if conflict:
            raise HTTPException(status_code=400, detail="លេខទូរស័ព្ទថ្មីនេះត្រូវបានប្រើដោយ User ផ្សេងហើយ!")
        user_collection.update_one({"phone": body.phone}, {"$set": {"phone": body.new_value}})
    else:
        raise HTTPException(status_code=400, detail="Field មិនត្រឹមត្រូវ!")

    return {"message": "Updated successfully"}