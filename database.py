from pymongo import MongoClient

# តភ្ជាប់ទៅកាន់ MongoDB Atlas
client = MongoClient("mongodb+srv://muthdaroth5_db_user:daroth12345@cluster0.qjzzsfp.mongodb.net/?appName=Cluster0")
db = client["food_delivery_db"]

# Collection សម្រាប់ទុកទិន្នន័យហាង និងម្ហូប
restaurant_collection = db["restaurants"]

# Collection សម្រាប់ទុកទិន្នន័យអ្នកប្រើប្រាស់ (User)
user_collection = db["users"]

print("តភ្ជាប់ទៅកាន់ MongoDB Atlas រួចរាល់!")