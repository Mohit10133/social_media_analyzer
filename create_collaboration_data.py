# create_collaboration_data.py
# A dedicated script to generate sample influencer users and collaboration requests.

import random
from app import create_app, db, bcrypt
from app.models import User, Collaboration

def create_influencers():
    """Creates a sample set of influencer users."""
    influencers = []
    # NEW: Realistic names and their corresponding niches
    sample_data = [
        {"name": "AriaChen", "niche": "Fashion"},
        {"name": "PixelPilot", "niche": "Gaming"},
        {"name": "LeoVentures", "niche": "Travel"},
        {"name": "GourmetGia", "niche": "Food"}
    ]

    for i, data in enumerate(sample_data):
        username = data["name"]
        hashed_password = bcrypt.generate_password_hash(f"password{i+1}").decode('utf-8')
        
        user = User(
            username=username,
            email=f"{username.lower()}@trend-analyzer.com",
            password_hash=hashed_password,
            user_type='influencer',
            niche=data["niche"]
        )
        influencers.append(user)
    return influencers

def create_sample_collaborations(influencers):
    """Creates a sample of collaboration requests between the influencers."""
    # Ensure we have enough influencers to create collaborations
    if len(influencers) < 4:
        print("Not enough influencers to create sample collaborations.")
        return []

    collabs = [
        # A pending request from AriaChen (Fashion) to PixelPilot (Gaming)
        Collaboration(requester_id=influencers[0].id, recipient_id=influencers[1].id, status='pending'),
        # An accepted request between LeoVentures (Travel) and AriaChen (Fashion)
        Collaboration(requester_id=influencers[2].id, recipient_id=influencers[0].id, status='accepted'),
        # A declined request from GourmetGia (Food) to PixelPilot (Gaming)
        Collaboration(requester_id=influencers[3].id, recipient_id=influencers[1].id, status='declined'),
        # Another pending request from PixelPilot (Gaming) to GourmetGia (Food)
        Collaboration(requester_id=influencers[1].id, recipient_id=influencers[3].id, status='pending')
    ]
    return collabs

def generate_collab_data():
    """Main function to clear and populate collaboration-related data."""
    app = create_app()
    # FIXED: Changed app.app.context() to app.app_context()
    with app.app_context():
        print("Deleting old collaboration data and sample influencer users...")
        # Find and delete old sample users and their collaborations
        sample_users = User.query.filter(User.email.like('%@trend-analyzer.com')).all()
        for user in sample_users:
            Collaboration.query.filter((Collaboration.requester_id == user.id) | (Collaboration.recipient_id == user.id)).delete()
            db.session.delete(user)
        db.session.commit()
        print("Old data cleared.")

        print("Generating 4 new sample influencer users...")
        influencers_to_create = create_influencers()
        db.session.add_all(influencers_to_create)
        db.session.commit()
        print("Sample influencers created.")

        print("Generating sample collaboration requests...")
        influencers_with_ids = User.query.filter(User.email.like('%@trend-analyzer.com')).all()
        if influencers_with_ids and len(influencers_with_ids) >= 4:
            collaborations = create_sample_collaborations(influencers_with_ids)
            db.session.add_all(collaborations)
            db.session.commit()
            print("Sample collaborations created.")
        else:
            print("Could not find enough sample influencers to create collaborations for.")
        
        print("\nCollaboration data generation complete!")

if __name__ == "__main__":
    generate_collab_data()
