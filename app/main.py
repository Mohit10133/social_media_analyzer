# app/main.py
# This file contains the main routes and the advanced API endpoints.

from flask import Blueprint, render_template, jsonify, request, flash, redirect, url_for
from flask_login import login_required, current_user
from .models import Trend, Author, Advertisement, Application, BrandProfile, User, Collaboration, Notification
from . import db
from sqlalchemy import func, or_, and_
from collections import Counter
from datetime import datetime, timedelta, timezone

# Import the Gemini AI service
from .services import analyze_content_with_gemini, analyze_image_with_gemini, get_trend_forecast

main = Blueprint('main', __name__)

# --- CORE ROUTES ---
@main.route('/')
def index(): return render_template('index.html')

@main.route('/landing')
@login_required
def landing_page():
    if current_user.user_type == 'brand':
        my_ads = Advertisement.query.filter_by(brand_id=current_user.id).all()
        active_campaigns = len([ad for ad in my_ads if ad.status == 'Active'])
        total_applicants = sum(len(ad.applications) for ad in my_ads)
        top_trend_in_niche = Trend.query.filter(Trend.category == current_user.niche).order_by(Trend.engagement_count.desc()).first()
        top_trend = top_trend_in_niche.hashtag if top_trend_in_niche else None
        return render_template('main/brand_landing_page.html',
                               active_campaigns=active_campaigns,
                               total_applicants=total_applicants,
                               top_trend=top_trend)
    else:
        return render_template('main/landing_page.html')


@main.route('/dashboard')
@login_required
def dashboard(): return render_template('main/dashboard.html')

# --- API FOR DASHBOARD ---
@main.route('/api/dashboard-data')
@login_required
def get_dashboard_data():
    category = request.args.get('category', 'all')
    platform = request.args.get('platform', 'all')
    days = int(request.args.get('days', 30))
    search_query = request.args.get('search', None)
    location = request.args.get('location', 'all')
    
    query = Trend.query.join(Author)
    
    if days > 0:
        start_date = datetime.now(timezone.utc) - timedelta(days=days)
        query = query.filter(Trend.timestamp >= start_date)
    
    if category != 'all':
        query = query.filter(Trend.category == category)
    if platform != 'all':
        query = query.filter(Trend.platform == platform)
    if location != 'all':
        query = query.filter(Author.audience_location == location)
    if search_query:
        query = query.filter(Trend.hashtag.ilike(f"%{search_query}%") | Trend.secondary_keywords.ilike(f"%{search_query}%"))

    trends = query.order_by(Trend.timestamp.desc()).limit(1000).all()

    response = {"kpis": {}, "charts": {}, "table": [], "recommendations": [], "forecast": []}
    
    if not trends:
        return jsonify(response)
        
    total_posts = len(trends)
    hashtag_counts = Counter(t.hashtag for t in trends)
    top_hashtag = hashtag_counts.most_common(1)[0][0] if hashtag_counts else "N/A"
    
    response["kpis"] = {
        "total_posts": total_posts, "top_hashtag": top_hashtag,
        "highest_engagement": max(t.engagement_count for t in trends),
        "avg_post_sentiment": sum(t.post_sentiment for t in trends) / total_posts
    }

    velocity_data = Counter(t.timestamp.strftime('%Y-%m-%d') for t in trends)
    velocity_interpretation = "Consistent activity."
    if len(velocity_data) > 2:
        recent_days = sorted(velocity_data.keys())[-3:]
        if velocity_data.get(recent_days[2], 0) > velocity_data.get(recent_days[0], 0):
            velocity_interpretation = "Insight: This trend is gaining momentum."
        else:
            velocity_interpretation = "Insight: This trend appears to be stable or fading."

    geo_data = Counter(t.author.audience_location for t in trends)
    top_country = geo_data.most_common(1)[0][0] if geo_data else "N/A"
    geo_interpretation = f"Insight: Most active in {top_country}."

    format_data = Counter(t.post_type for t in trends)
    top_format = format_data.most_common(1)[0][0] if format_data else "N/A"
    format_interpretation = f"Insight: '{top_format}' content drives the most engagement."

    def calculate_opportunity_score(trend):
        score = min((trend.engagement_count / 5000), 40) + ((trend.post_sentiment + 1) * 10)
        if hasattr(current_user, 'niche') and current_user.niche == trend.category: score += 30
        score += min(trend.virality_score, 10)
        return int(score)

    top_trends_with_scores = sorted(trends, key=calculate_opportunity_score, reverse=True)[:5]
    opportunity_interpretation = "Insight: Your top 5 trends, scored for your niche."

    response["charts"] = {
        "velocity": {"data": dict(sorted(velocity_data.items())), "interpretation": velocity_interpretation},
        "geo": {"data": geo_data, "interpretation": geo_interpretation},
        "format": {"data": format_data, "interpretation": format_interpretation},
        "opportunity_trends": {"data": {t.hashtag: calculate_opportunity_score(t) for t in top_trends_with_scores}, "interpretation": opportunity_interpretation}
    }
    
    if top_trends_with_scores:
        best_opp = top_trends_with_scores[0]
        response["recommendations"].append(f"POST THIS: The trend '{best_opp.hashtag}' has the highest Opportunity Score for you.")
        response["recommendations"].append(f"USE THIS FORMAT: '{top_format}' is the best performing content type for this topic.")

    response["table"] = [{"hashtag": t.hashtag, "category": t.category, "engagement": t.engagement_count, "opportunity_score": calculate_opportunity_score(t)} for t in sorted(trends, key=lambda t: t.timestamp, reverse=True)[:100]]
    
    # --- Trend Forecast Logic ---
    def calculate_growth_score(trend):
        score = 0
        share_ratio = (trend.share_count / trend.engagement_count) if trend.engagement_count > 0 else 0
        score += min(share_ratio * 200, 40)
        score += min((trend.comment_count / 100), 30)
        if trend.author.followers > 100000:
            score += 30
        return int(score)

    emerging_trends = sorted(trends, key=calculate_growth_score, reverse=True)[:3]
    forecast_data = []
    for trend in emerging_trends:
        growth_score = calculate_growth_score(trend)
        # Only forecast trends with a meaningful growth score
        if growth_score > 50:
            trend_data_for_ai = {
                "hashtag": trend.hashtag,
                "category": trend.category,
                "growth_score": growth_score
            }
            # Call the AI service to get the prediction
            prediction_result = get_trend_forecast(trend_data_for_ai)
            forecast_data.append({
                "hashtag": trend.hashtag,
                "growth_score": growth_score,
                "prediction": prediction_result.get("prediction", "N/A"),
                "explanation": prediction_result.get("explanation", "N/A")
            })
    response["forecast"] = forecast_data

    return jsonify(response)

# --- API FOR CONTENT IDEA LAB ---
@main.route('/api/generate-hashtags', methods=['POST'])
@login_required
def generate_hashtags():
    data = request.get_json()
    idea = data.get('idea', '').lower()
    primary_topic = data.get('topic')
    if not idea or not primary_topic: return jsonify({})
    primary_hashtags = set()
    community_hashtags = set()
    top_trends_in_topic = Trend.query.filter(Trend.category == primary_topic).order_by(Trend.engagement_count.desc()).limit(10).all()
    for trend in top_trends_in_topic:
        primary_hashtags.add(trend.hashtag)
        community_hashtags.update(f"#{w.strip()}" for w in trend.secondary_keywords.split(','))
    return jsonify({ "primary": list(primary_hashtags)[:5], "community": list(community_hashtags)[:5], "broad": ["#Trending", "#Viral", "#ExplorePage", f"#{primary_topic.lower()}"] })

# --- BRAND CONNECTIONS ROUTES ---
@main.route('/brands', methods=['GET', 'POST'])
@login_required
def brands():
    if current_user.user_type == 'brand':
        if request.method == 'POST':
            new_ad = Advertisement(title=request.form.get('title'), description=request.form.get('description'), niche=request.form.get('niche'), compensation_type=request.form.get('compensation_type'), budget=request.form.get('budget'), deliverables=request.form.get('deliverables'), brand_id=current_user.id)
            db.session.add(new_ad)
            db.session.commit()
            flash('Your new campaign has been posted!', 'success')
            return redirect(url_for('main.brands'))
        my_ads = Advertisement.query.filter_by(brand_id=current_user.id).order_by(Advertisement.date_posted.desc()).all()
        return render_template('main/brands.html', my_ads=my_ads)
    else:
        all_ads = Advertisement.query.order_by(Advertisement.date_posted.desc()).all()
        return render_template('main/brands.html', all_ads=all_ads)

@main.route('/advertisement/<int:ad_id>')
@login_required
def advertisement_detail(ad_id):
    ad = Advertisement.query.get_or_404(ad_id)
    has_applied = False
    if current_user.user_type == 'influencer':
        if Application.query.filter_by(advertisement_id=ad.id, influencer_id=current_user.id).first():
            has_applied = True
    return render_template('main/advertisement_detail.html', ad=ad, has_applied=has_applied)

@main.route('/advertisement/<int:ad_id>/apply', methods=['POST'])
@login_required
def apply_for_ad(ad_id):
    if current_user.user_type != 'influencer':
        flash('Only influencers can apply for campaigns.', 'danger')
        return redirect(url_for('main.brands'))
    ad = Advertisement.query.get_or_404(ad_id)
    if Application.query.filter_by(advertisement_id=ad.id, influencer_id=current_user.id).first():
        flash('You have already applied for this campaign.', 'info')
        return redirect(url_for('main.advertisement_detail', ad_id=ad.id))
    
    new_application = Application(advertisement_id=ad.id, influencer_id=current_user.id)
    notif = Notification(user_id=ad.brand_id, message=f"{current_user.username} applied to your campaign: '{ad.title}'", link=url_for('main.manage_campaign', ad_id=ad.id))
    db.session.add(new_application)
    db.session.add(notif)
    db.session.commit()
    flash('Your application has been submitted successfully!', 'success')
    return redirect(url_for('main.advertisement_detail', ad_id=ad.id))

# --- CAMPAIGN MANAGEMENT ROUTES ---
@main.route('/manage-campaign/<int:ad_id>')
@login_required
def manage_campaign(ad_id):
    ad = Advertisement.query.get_or_404(ad_id)
    if ad.brand_id != current_user.id:
        flash("You are not authorized to view this page.", "danger")
        return redirect(url_for('main.brands'))
    return render_template('main/manage_campaign.html', ad=ad)

@main.route('/application/<int:app_id>/<action>', methods=['POST'])
@login_required
def handle_application(app_id, action):
    application = Application.query.get_or_404(app_id)
    ad = application.advertisement
    if ad.brand_id != current_user.id:
        flash("You are not authorized to perform this action.", "danger")
        return redirect(url_for('main.brands'))
    
    if action in ['Shortlisted', 'Rejected', 'Hired']:
        application.status = action
        notif = Notification(user_id=application.influencer_id, message=f"Your application for '{ad.title}' was updated to {action}.", link=url_for('main.advertisement_detail', ad_id=ad.id))
        db.session.add(notif)
        db.session.commit()
        flash(f"Applicant status updated to {action}.", "success")
    
    return redirect(url_for('main.manage_campaign', ad_id=ad.id))

# --- INFLUENCER COLLABORATIONS ROUTES ---
@main.route('/collaborations')
@login_required
def collaborations():
    if current_user.user_type != 'influencer':
        flash("This feature is for influencers only.", "danger")
        return redirect(url_for('main.landing_page'))
    other_influencers = User.query.filter(User.user_type == 'influencer', User.id != current_user.id).all()
    sent_request_ids = [c.recipient_id for c in Collaboration.query.filter_by(requester_id=current_user.id).all()]
    received_request_ids = [c.requester_id for c in Collaboration.query.filter_by(recipient_id=current_user.id).all()]
    incoming_requests = Collaboration.query.filter_by(recipient_id=current_user.id, status='pending').all()
    outgoing_requests = Collaboration.query.filter_by(requester_id=current_user.id, status='pending').all()
    accepted_collabs = Collaboration.query.filter(or_(Collaboration.requester_id == current_user.id, Collaboration.recipient_id == current_user.id), Collaboration.status == 'accepted').all()
    return render_template('main/collaborations.html', influencers=other_influencers, sent_request_ids=sent_request_ids, received_request_ids=received_request_ids, incoming_requests=incoming_requests, outgoing_requests=outgoing_requests, accepted_collabs=accepted_collabs)

@main.route('/collaborate/<int:recipient_id>', methods=['POST'])
@login_required
def send_collaboration_request(recipient_id):
    if current_user.user_type != 'influencer':
        flash("Only influencers can send collaboration requests.", "danger")
        return redirect(url_for('main.landing_page'))
    if current_user.id == recipient_id:
        flash("You cannot collaborate with yourself.", "warning")
        return redirect(url_for('main.collaborations'))
    existing_collab = Collaboration.query.filter(or_(and_(Collaboration.requester_id == current_user.id, Collaboration.recipient_id == recipient_id), and_(Collaboration.requester_id == recipient_id, Collaboration.recipient_id == current_user.id))).first()
    if existing_collab:
        flash("A collaboration request already exists with this user.", "info")
        return redirect(url_for('main.collaborations'))
    
    new_collab = Collaboration(requester_id=current_user.id, recipient_id=recipient_id)
    notif = Notification(user_id=recipient_id, message=f"You have a new collaboration request from {current_user.username}.", link=url_for('main.collaborations'))
    db.session.add(new_collab)
    db.session.add(notif)
    db.session.commit()
    flash("Collaboration request sent!", "success")
    return redirect(url_for('main.collaborations'))

@main.route('/collaboration/<int:collab_id>/<action>', methods=['POST'])
@login_required
def handle_collaboration_request(collab_id, action):
    collab = Collaboration.query.get_or_404(collab_id)
    if collab.recipient_id != current_user.id:
        flash("You are not authorized to perform this action.", "danger")
        return redirect(url_for('main.collaborations'))
    
    if action == 'accept':
        collab.status = 'accepted'
        notif = Notification(user_id=collab.requester_id, message=f"{current_user.username} accepted your collaboration request.", link=url_for('main.collaborations'))
        db.session.add(notif)
        flash(f"You have accepted the collaboration request from {collab.requester.username}!", "success")
    elif action == 'decline':
        collab.status = 'declined'
        flash(f"You have declined the collaboration request from {collab.requester.username}.", "info")
    
    db.session.commit()
    return redirect(url_for('main.collaborations'))

# --- CONTENT RESONANCE ANALYZER ROUTES ---
@main.route('/analyzer')
@login_required
def analyzer():
    """Renders the Content Resonance Analyzer page."""
    return render_template('main/analyzer.html')

@main.route('/api/analyze-content', methods=['POST'])
@login_required
def analyze_content():
    """Analyzes text by calling the Gemini service."""
    content = request.json.get('content', '')
    if not content:
        return jsonify({"error": "Content cannot be empty."}), 400
    analysis_result = analyze_content_with_gemini(content)
    return jsonify(analysis_result)

@main.route('/api/analyze-image', methods=['POST'])
@login_required
def analyze_image():
    """Handles the image upload and full analysis workflow."""
    if 'image' not in request.files:
        return jsonify({"error": "No image file provided."}), 400
    
    file = request.files['image']
    image_data = file.read()
    
    caption_style = request.form.get('caption_style', 'Storytelling')
    hashtag_count = int(request.form.get('hashtag_count', 10))

    analysis_result = analyze_image_with_gemini(image_data, caption_style, hashtag_count)
    
    if "error" in analysis_result:
        return jsonify(analysis_result), 500

    return jsonify(analysis_result)

# --- PROFILE & SETTINGS ROUTES ---
@main.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """Handles viewing and updating user profile information."""
    if request.method == 'POST':
        current_user.username = request.form.get('username')
        current_user.email = request.form.get('email')
        if current_user.user_type == 'influencer':
            current_user.niche = request.form.get('niche')
            current_user.followers_instagram = int(request.form.get('followers_instagram', 0))
            current_user.followers_tiktok = int(request.form.get('followers_tiktok', 0))
            current_user.followers_youtube = int(request.form.get('followers_youtube', 0))
        elif current_user.user_type == 'brand':
            if not current_user.brand_profile:
                current_user.brand_profile = BrandProfile(user_id=current_user.id)
            current_user.brand_profile.brand_name = request.form.get('brand_name')
            current_user.brand_profile.website = request.form.get('website')
            current_user.brand_profile.description = request.form.get('description')
        db.session.commit()
        flash('Your profile has been updated successfully!', 'success')
        return redirect(url_for('main.profile'))
    return render_template('main/profile.html')

@main.route('/settings')
@login_required
def settings(): return render_template('main/settings.html')

# --- NOTIFICATION API ROUTES ---
@main.route('/api/notifications')
@login_required
def get_notifications():
    """Fetches notifications for the current user."""
    notifications = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.timestamp.desc()).limit(10).all()
    unread_count = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
    
    return jsonify({
        "notifications": [
            {
                "id": n.id,
                "message": n.message,
                "link": n.link,
                "is_read": n.is_read,
                "timestamp": n.timestamp.strftime("%b %d, %Y at %I:%M %p")
            } for n in notifications
        ],
        "unread_count": unread_count
    })

@main.route('/api/notifications/mark-read', methods=['POST'])
@login_required
def mark_notifications_as_read():
    """Marks all unread notifications for the current user as read."""
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({"is_read": True})
    db.session.commit()
    return jsonify({"success": True})

# --- INFLUENCER DISCOVERY ROUTE ---
@main.route('/discover')
@login_required
def discover():
    """Renders the influencer discovery page for brands."""
    if current_user.user_type != 'brand':
        flash("This feature is for brands only.", "danger")
        return redirect(url_for('main.landing_page'))
    
    influencers = User.query.filter_by(user_type='influencer').all()
    return render_template('main/discover.html', influencers=influencers)
