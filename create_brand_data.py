# create_brand_data.py
# A dedicated script to generate and populate the database with brand and advertisement data.

import random
from app import create_app, db, bcrypt
from app.models import User, BrandProfile, Advertisement, Application

# --- Configuration ---
NUM_BRANDS = 20
NUM_CAMPAIGNS = 30

# --- Data Pools ---
CATEGORIES = ["Technology", "Fashion", "Gaming", "Travel", "Food"]
COMPENSATION_TYPES = ["Paid", "Gifted", "Commission"]
BRAND_NAMES = ["Aura Beauty", "Nexus Tech", "Wanderlust Gear", "GamerFuel", "EcoChic", "GourmetBox", "Innovate AI", "Zenith Wear"]
CAMPAIGN_ADJECTIVES = ["Exclusive", "Summer", "Next-Gen", "Sustainable", "Global", "Holiday", "Viral"]
BUDGET_RANGES = ["$500 - $1000", "$1000 - $2500", "$2500 - $5000", "$5000+"]
DELIVERABLES_EXAMPLES = ["1 Instagram Reel, 3 Stories", "1 TikTok Video, 2 Story mentions", "1 YouTube Integration", "3 Instagram Posts"]


def create_brands():
    """Creates brand users and their corresponding profiles."""
    brands = []
    for i in range(NUM_BRANDS):
        brand_name = f"{random.choice(BRAND_NAMES)}{i+1}"
        hashed_password = bcrypt.generate_password_hash(f"password_brand_{i}").decode('utf-8')
        
        user = User(
            username=brand_name.lower().replace(" ", ""),
            email=f"{brand_name.lower().replace(' ', '')}@example.com",
            password_hash=hashed_password,
            user_type='brand',
            niche=random.choice(CATEGORIES)
            # FIXED: Removed the invalid 'followers=0' argument
        )
        
        # Create and attach the brand profile
        user.brand_profile = BrandProfile(
            brand_name=brand_name,
            website=f"https://www.{brand_name.lower().replace(' ', '')}.com",
            description=f"A leading company in the {user.niche} space, looking for creative partners."
        )
        brands.append(user)
    return brands

def create_advertisements(brands):
    """Creates campaign advertisements posted by the brands."""
    ads = []
    for _ in range(NUM_CAMPAIGNS):
        brand = random.choice(brands)
        niche = brand.niche
        
        ad = Advertisement(
            brand_id=brand.id,
            title=f"{random.choice(CAMPAIGN_ADJECTIVES)} {niche} Campaign",
            description=f"We are looking for exciting influencers in the {niche} niche to partner with for our new campaign. Show us your creativity!",
            niche=niche,
            compensation_type=random.choice(COMPENSATION_TYPES),
            budget=random.choice(BUDGET_RANGES),
            deliverables=random.choice(DELIVERABLES_EXAMPLES),
            status='Active'
        )
        ads.append(ad)
    return ads

def generate_brand_data():
    """Main function to clear and populate brand-related data."""
    app = create_app()
    with app.app_context():
        print("Deleting old brand and advertisement data...")
        # Delete in order of dependency: applications -> advertisements -> brand profiles -> brand users
        Application.query.delete()
        Advertisement.query.delete()
        BrandProfile.query.delete()
        User.query.filter_by(user_type='brand').delete()
        db.session.commit()
        print("Old data cleared.")

        print(f"Generating {NUM_BRANDS} new brand users and profiles...")
        brands_to_create = create_brands()
        db.session.add_all(brands_to_create)
        db.session.commit()
        print("Brands created.")

        print(f"Generating {NUM_CAMPAIGNS} new advertisements...")
        brands_with_ids = User.query.filter_by(user_type='brand').all()
        if brands_with_ids:
            advertisements = create_advertisements(brands_with_ids)
            db.session.add_all(advertisements)
            db.session.commit()
            print("Advertisements created.")
        else:
            print("No brands found to create advertisements for.")
        
        print("\nBrand and campaign data generation complete!")

if __name__ == "__main__":
    generate_brand_data()
