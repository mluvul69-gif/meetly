import sqlite3
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change this to Flutter IP in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------- DATABASE SETUP -----------

DB_FILE = "business.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Business table
    c.execute('''
        CREATE TABLE IF NOT EXISTS business (
            id INTEGER PRIMARY KEY,
            name TEXT,
            location TEXT,
            description TEXT,
            website TEXT,
            socials TEXT,
            phone TEXT,
            logo TEXT,
            coverPhoto TEXT,
            verified INTEGER,
            totalRevenue TEXT,
            partnerships TEXT,
            pendingApprovals TEXT,
            catalogItems TEXT,
            requests TEXT
        )
    ''')
    # Products table
    c.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            business_id INTEGER,
            name TEXT,
            verified INTEGER,
            date TEXT,
            image TEXT,
            price TEXT,
            description TEXT,
            FOREIGN KEY(business_id) REFERENCES business(id)
        )
    ''')
    # Insert default business if not exists
    c.execute("SELECT COUNT(*) FROM business")
    if c.fetchone()[0] == 0:
        c.execute('''
            INSERT INTO business (
                name, location, description, website, socials, phone,
                logo, coverPhoto, verified, totalRevenue, partnerships, pendingApprovals,
                catalogItems, requests
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        ''', (
            "Trusty Software", "Johannesburg", "We provide high-quality software and mobile apps.",
            "www.trustysoftware.com", "@trustysoftware", "+27 123 456 789",
            "assets/business_logo.png", "assets/cover_photo.png", 1,
            "R12,500", "8", "3", "25", "4"
        ))
    conn.commit()
    conn.close()

init_db()

# ----------- DATA MODELS -----------

class Product(BaseModel):
    name: str
    verified: bool
    date: str
    image: str
    price: str
    description: str

class Profile(BaseModel):
    name: str
    location: str
    description: str
    website: str
    socials: str
    phone: str
    logo: str
    coverPhoto: str
    verified: bool
    totalRevenue: str
    partnerships: str
    pendingApprovals: str
    catalogItems: str
    requests: str
    products: List[Product] = []

# ----------- ENDPOINTS -----------

@app.get("/get_profile")
def get_profile():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Get business info (we assume single business with id=1)
    c.execute("SELECT * FROM business WHERE id=1")
    row = c.fetchone()
    business_columns = [desc[0] for desc in c.description]
    business_data = dict(zip(business_columns, row))
    # Get products
    c.execute("SELECT * FROM products WHERE business_id=1")
    product_rows = c.fetchall()
    products = []
    for p in product_rows:
        products.append({
            "name": p[2],
            "verified": bool(p[3]),
            "date": p[4],
            "image": p[5],
            "price": p[6],
            "description": p[7]
        })
    business_data["products"] = products
    conn.close()
    # Convert verified from 0/1 to bool
    business_data["verified"] = bool(business_data["verified"])
    return business_data

@app.post("/update_profile")
def update_profile(profile: Profile):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Update business info
    c.execute('''
        UPDATE business SET
            name=?, location=?, description=?, website=?, socials=?, phone=?,
            logo=?, coverPhoto=?, verified=?, totalRevenue=?, partnerships=?,
            pendingApprovals=?, catalogItems=?, requests=?
        WHERE id=1
    ''', (
        profile.name, profile.location, profile.description, profile.website, profile.socials,
        profile.phone, profile.logo, profile.coverPhoto, int(profile.verified),
        profile.totalRevenue, profile.partnerships, profile.pendingApprovals,
        profile.catalogItems, profile.requests
    ))
    # Clear and re-insert products
    c.execute("DELETE FROM products WHERE business_id=1")
    for p in profile.products:
        c.execute('''
            INSERT INTO products (
                business_id, name, verified, date, image, price, description
            ) VALUES (?,?,?,?,?,?,?)
        ''', (
            1, p.name, int(p.verified), p.date, p.image, p.price, p.description
        ))
    conn.commit()
    conn.close()
    return {"message": "Profile updated successfully!"}