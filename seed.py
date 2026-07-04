from database import restaurant_collection

def seed_data():
    print("កំពុងលុបទិន្នន័យចាស់...")
    restaurant_collection.delete_many({})

    categories = ["Khmer Cuisine", "Fast Food", "Coffee & Bakery", "Asian Fusion"]
    real_names = [
        "Kuyteav Phnom Penh", "Lot Cha Special", "Nom Banh Chok Angkor", "Bay Srob High School", "Prahok Ktis Town",
        "Burger King Riverside", "Pizza Company Mall", "Lucky Burger", "KFC Monivong", "Potato Corner",
        "Brown Coffee", "Starbucks Reserve", "Tube Coffee", "Amazon Café", "Park Café",
        "Sushi Bar", "Dim Sum House", "The Ramen Shop", "Korean BBQ Grill", "Thai Express",
        "Sakal Garden", "Malis Restaurant", "Romdeng", "Friends the Restaurant", "Viroth's",
        "The Glasshouse", "Piccola Italia", "Dosa Corner", "Irrawaddy", "Le Comptoir"
    ]

    menu_items = {
        "Khmer Cuisine": ["Kuyteav", "Nom Banh Chok", "Bay Srob", "Amok Fish", "Beef Lok Lak", "Prahok Ktis", "Somlor Kako", "Grilled Fish", "Stir-fried Morning Glory", "Chicken Curry", "Beef Skewers", "Papaya Salad", "Sour Soup", "Deep Fried Pork", "Khmer Noodle"],
        "Fast Food": ["Cheeseburger", "Crispy Chicken", "French Fries", "Chicken Nuggets", "Hot Dog", "Onion Rings", "Fish Burger", "Pizza Slice", "Chicken Wings", "Beef Taco", "Sandwich", "Popcorn Chicken", "Zinger Burger", "Ice Cream Cone", "Soft Drink"],
        "Coffee & Bakery": ["Iced Latte", "Cappuccino", "Americano", "Croissant", "Chocolate Cake", "Blueberry Muffin", "Green Tea Latte", "Caramel Macchiato", "Espresso", "Pain au Chocolat", "Cheesecake", "Matcha Frappe", "Lemon Tart", "Bagel", "Iced Tea"],
        "Asian Fusion": ["Salmon Sushi", "Shrimp Tempura", "Pork Gyoza", "Ramen Noodles", "Bibimbap", "Kimchi", "Pad Thai", "Spring Rolls", "Miso Soup", "Teriyaki Chicken", "Tuna Sashimi", "Mapo Tofu", "Peking Duck", "Thai Green Curry", "Tom Yum Soup"]
    }

    restaurants = []
    for i in range(30):
        cat = categories[i % 4]
        
        menu = []
        base_items = menu_items[cat]
        for j in range(15):
            menu.append({
                "item": base_items[j],
                "price": round(2.5 + (j * 0.5), 2)
            })

        shop = {
            "id": i + 1,
            "name": real_names[i],
            "category": cat,
            "rating": 4.8,
            "address": f"No. {i+1}, Phnom Penh",
            "image_url": f"https://example.com/images/shop_{i+1}.jpg",
            "delivery_fee": 1.25,
            "menu": menu
        }
        restaurants.append(shop)
    
    restaurant_collection.insert_many(restaurants)
    print(f"ជោគជ័យ: បានបញ្ចូល {len(restaurants)} ហាង ជាមួយ Menu ១៥មុខក្នុងមួយហាង!")

if __name__ == "__main__":
    seed_data()