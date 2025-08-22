# app/services.py
# This file contains services that interact with external APIs and local AI models.

import google.generativeai as genai
import os
import json
from PIL import Image
import io

# --- Gemini API Configuration ---
API_KEY = os.environ.get("GOOGLE_API_KEY") or "AIzaSyD6rkcOxa6yPDjKYzTHHXv6aZs05rfUTd4" 

try:
    genai.configure(api_key=API_KEY)
    text_model = genai.GenerativeModel('gemini-1.5-flash')
    vision_model = genai.GenerativeModel('gemini-1.5-flash')
    print("Gemini AI services configured successfully.")
except Exception as e:
    print(f"Error configuring Gemini AI: {e}")
    text_model = None
    vision_model = None

# --- Text Analysis Service ---
def analyze_content_with_gemini(content: str) -> dict:
    if not text_model:
        return {"tone": "Error", "risk": "High", "explanation": "AI service not configured."}
    prompt = f"""
    You are an expert social media strategist. Analyze the following caption.
    Caption: "{content}"
    Determine its primary Tone (e.g., Inspirational, Humorous), its Brand Safety Risk (Low, Moderate, High), 
    and provide a one-sentence Explanation for the risk.
    Return your answer ONLY in a structured JSON format: 
    {{"tone": "Your Tone", "risk": "Your Risk", "explanation": "Your explanation."}}
    """
    try:
        response = text_model.generate_content(prompt)
        cleaned_response = response.text.strip().replace('```json', '').replace('```', '').strip()
        return json.loads(cleaned_response)
    except Exception as e:
        return {"tone": "Error", "risk": "High", "explanation": f"AI analysis failed: {e}"}


# --- Image Analysis Service ---
def analyze_image_with_gemini(image_data: bytes, caption_style: str, hashtag_count: int) -> dict:
    if not vision_model:
        return {"error": "Vision AI service not configured."}
    try:
        img = Image.open(io.BytesIO(image_data))
        prompt = f"""
        You are an expert social media content creator. Analyze the provided image.
        Perform the following tasks and provide the output ONLY in a structured JSON format.

        1.  **Generate 10 Captions:** Create a JSON array of 10 unique, engaging captions for this image in a '{caption_style}' style.
        2.  **Generate Hashtags:** Create a JSON array of {hashtag_count} relevant hashtags.
        3.  **Provide Feedback:** Act as an AI Art Director. Provide a JSON array of 3 actionable suggestions to improve the image.

        Here is the required JSON structure:
        {{"captions": ["Caption 1", ...], "hashtags": ["#hashtag1", ...], "suggestions": ["Suggestion 1", ...]}}
        """
        response = vision_model.generate_content([prompt, img])
        cleaned_response = response.text.strip().replace('```json', '').replace('```', '').strip()
        return json.loads(cleaned_response)
    except Exception as e:
        return {"error": f"An error occurred during AI analysis: {e}"}

# --- NEW: Trend Forecast Service ---
def get_trend_forecast(trend_data: dict) -> dict:
    """
    Uses Gemini to predict the future trajectory of a trend based on its data.
    """
    if not text_model:
        return {
            "prediction": "Error",
            "explanation": "AI service not configured."
        }

    # Create a summary of the trend data to send to the AI
    data_summary = (
        f"Hashtag: {trend_data['hashtag']}\n"
        f"Category: {trend_data['category']}\n"
        f"Current Growth Score: {trend_data['growth_score']}/100\n"
        f"Description: This trend is showing early signs of high viral potential, "
        f"driven by a high share-to-like ratio and adoption by major influencers."
    )

    prompt = f"""
    You are a professional social media trend forecaster. Based on the following data summary for an emerging trend, 
    predict its future trajectory and provide a one-sentence explanation for your prediction.

    Data Summary:
    {data_summary}

    Choose your prediction from this list: ['Will likely peak in 1-2 weeks', 'Has potential for long-term growth', 'Niche trend with a dedicated audience', 'Likely a short-lived meme trend'].

    Provide your answer ONLY in a structured JSON format like this:
    {{
        "prediction": "Your Chosen Prediction",
        "explanation": "Your one-sentence explanation for why you chose it."
    }}
    """
    try:
        response = text_model.generate_content(prompt)
        cleaned_response = response.text.strip().replace('```json', '').replace('```', '').strip()
        return json.loads(cleaned_response)
    except Exception as e:
        return {
            "prediction": "Error",
            "explanation": f"AI forecast failed: {e}"
        }
