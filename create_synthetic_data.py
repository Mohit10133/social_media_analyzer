# create_synthetic_data.py
# A script to generate a realistic ecosystem of authors, trends, brands, and advertisements.

import random
from datetime import datetime, timedelta, timezone
from app import create_app, db, bcrypt
from app.models import Trend, Author, User, BrandProfile, Advertisement, Application, Collaboration, Notification

# --- Configuration ---
NUM_AUTHORS = 200
NUM_POSTS = 1000
NUM_BRANDS = 20
NUM_CAMPAIGNS = 30

# --- Data Pools ---
CATEGORIES = ["Technology", "Fashion", "Gaming", "Travel", "Food"]
PLATFORMS = ["TikTok", "Instagram", "Twitter"]
LOCATIONS = ["USA", "UK", "India", "Brazil", "Japan", "Germany", "Canada", "Australia"]
AGE_GROUPS = ["13-17", "18-24", "25-34", "35-44", "45+"]
POST_TYPES = ["Video", "Image", "Text"]
COMPENSATION_TYPES = ["Paid", "Gifted", "Commission"]
BRAND_NAMES = ["Aura Beauty", "Nexus Tech", "Wanderlust Gear", "GamerFuel", "EcoChic", "GourmetBox", "Innovate AI", "Zenith Wear"]
CAMPAIGN_ADJECTIVES = ["Exclusive", "Summer", "Next-Gen", "Sustainable", "Global", "Holiday", "Viral"]
BUDGET_RANGES = ["$500 - $1000", "$1000 - $2500", "$2500 - $5000", "$5000+"]
DELIVERABLES_EXAMPLES = ["1 Instagram Reel, 3 Stories", "1 TikTok Video, 2 Story mentions", "1 YouTube Integration", "3 Instagram Posts"]
TREND_CONFIG = {
    "Technology": { "hashtags": ["#AIinHealthcare", "#DevOpsTools", "#SmartHomeGadgets"], "keywords": ["innovation", "startup", "code", "AI"] },
    "Fashion": { "hashtags": ["#ParisFashionWeek", "#CottagecoreAesthetic", "#StreetStyleNY"], "keywords": ["OOTD", "designer", "runway", "vintage"] },
    "Gaming": { "hashtags": ["#IndieGameSpotlight", "#EldenRingLore", "#GamingSetupInspo"], "keywords": ["streamer", "RPG", "gameplay", "community"] },
    "Travel": { "hashtags": ["#SoloFemaleTraveler", "#DigitalNomadLife", "#UKHiddenGems"], "keywords": ["explore", "wanderlust", "itinerary", "adventure"] },
    "Food": { "hashtags": ["#Veganuary", "#MealPrepSunday", "#MichelinStarFood"], "keywords": ["recipe", "healthy", "gourmet", "kitchen"] }
}

def create_authors():
    """Creates a pool of unique simulated influencers."""
    authors = []
    for i in range(NUM_AUTHORS):
        author = Author(
            author_id_str=f"influencer_{10000 + i}",
            followers=random.randint(1000, 1500000),
            niche=random.choice(CATEGORIES),
            audience_age_group=random.choice(AGE_GROUPS),
            audience_location=random.choice(LOCATIONS)
        )
        authors.append(author)
    return authors

def create_trends(authors):
    """Creates trend posts with predictive metrics."""
    trends = []
    for _ in range(NUM_POSTS):
        author = random.choice(authors)
        category = author.niche
        hashtag = random.choice(TREND_CONFIG[category]["hashtags"])
        secondary_keywords = ", ".join(random.sample(TREND_CONFIG[category]["keywords"], k=2))
        caption = f"Talking about {hashtag}! What are your thoughts? #{secondary_keywords.split(', ')[0]}"
        
        likes = int(author.followers * random.uniform(0.01, 0.10))
        shares = int(likes * random.uniform(0.05, 0.20))
        comments = int(likes * random.uniform(0.01, 0.05))

        trend = Trend(
            hashtag=hashtag, category=category, platform=random.choice(PLATFORMS),
            post_sentiment=random.uniform(-1.0, 1.0),
            engagement_count=likes,
            timestamp=datetime.now(timezone.utc) - timedelta(hours=random.randint(0, 720)),
            author_id=author.id,
            post_type=random.choice(POST_TYPES),
            caption=caption,
            secondary_keywords=secondary_keywords,
            comment_sentiment=random.uniform(-1.0, 1.0),
            virality_score=(shares / author.followers) * 1000 if author.followers > 0 else 0,
            ctr=random.uniform(0.005, 0.05),
            share_count=shares,
            comment_count=comments
        )
        trends.append(trend)
    return trends

def create_brands_and_campaigns():
    """Creates brand users, profiles, and their advertisements."""
    brands = []
    for i in range(NUM_BRANDS):
        brand_name = f"{random.choice(BRAND_NAMES)}{i+1}"
        user = User(
            username=brand_name.lower().replace(" ", ""),
            email=f"{brand_name.lower().replace(' ', '')}@example.com",
            password_hash=bcrypt.generate_password_hash(f"password_brand_{i}").decode('utf-8'),
            user_type='brand',
            niche=random.choice(CATEGORIES)
        )
        user.brand_profile = BrandProfile(
            brand_name=brand_name,
            website=f"https://www.{brand_name.lower().replace(' ', '')}.com",
            description=f"A leading company in the {user.niche} space."
        )
        brands.append(user)
    db.session.add_all(brands)
    db.session.commit()

    ads = []
    brands_with_ids = User.query.filter_by(user_type='brand').all()
    for _ in range(NUM_CAMPAIGNS):
        brand = random.choice(brands_with_ids)
        niche = brand.niche
        ad = Advertisement(
            brand_id=brand.id,
            title=f"{random.choice(CAMPAIGN_ADJECTIVES)} {niche} Campaign",
            description=f"We are looking for exciting influencers in the {niche} niche.",
            niche=niche,
            compensation_type=random.choice(COMPENSATION_TYPES),
            budget=random.choice(BUDGET_RANGES),
            deliverables=random.choice(DELIVERABLES_EXAMPLES),
            status='Active'
        )
        ads.append(ad)
    db.session.add_all(ads)
    db.session.commit()

def generate_all_data():
    """Main function to clear and populate all data."""
    app = create_app()
    with app.app_context():
        print("Recreating entire database with new schema...")
        db.drop_all()
        db.create_all()
        print("Database recreated.")

        print(f"Generating {NUM_AUTHORS} authors (simulated influencers)...")
        authors = create_authors()
        db.session.add_all(authors)
        db.session.commit()
        print("Authors created.")

        authors_with_ids = Author.query.all()
        print(f"Generating {NUM_POSTS} trend posts...")
        trends = create_trends(authors_with_ids)
        db.session.add_all(trends)
        db.session.commit()
        print("Trend posts created.")

        # FIXED: Corrected the typo from NUM_CAMPAIGIGNS to NUM_CAMPAIGNS
        print(f"Generating {NUM_BRANDS} brand users and {NUM_CAMPAIGNS} campaigns...")
        create_brands_and_campaigns()
        print("Brands and campaigns created.")
        
        print("\nFull data generation complete!")

if __name__ == "__main__":
    generate_all_data()
