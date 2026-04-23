import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-1.5-flash')
else:
    model = None

def analyze_influencer(creator_data, brand_context):
    """
    Uses Gemini to analyze the creator, categorize them, and generate outreach.
    """
    if not model:
        return {"error": "GEMINI_API_KEY not configured"}

    prompt = f"""
    You are an Influencer Marketing AI. Analyze the following creator data and the target brand context.
    
    CREATOR DATA:
    - Platform: {creator_data.get('platform')}
    - Title/Channel: {creator_data.get('title') or creator_data.get('channel')}
    - Snippet: {creator_data.get('snippet')}
    - Recent Content: {', '.join(creator_data.get('recent_videos', []))}
    - Description: {creator_data.get('description', '')[:500]}
    
    BRAND CONTEXT:
    {brand_context}
    
    TASKS:
    1. Segment: Categorize the creator into one specific niche (e.g., Skincare Educator, Makeup Tutorialist, Product Reviewer).
    2. Vibe: Describe their content tone/vibe in 1 sentence.
    3. Fit Score: Score the brand-creator fit from 1 to 10.
    4. Collab Strategy: Recommend at least one collaboration type (e.g., Paid Sponsorship, Affiliate, Barter, UGC Partnership, Product Trial, Ambassador Program) based on their segment and fit.
    5. Outreach - Email (60-90 words): Write a professional pitch. Mention a specific topic from their recent content. Focus on collaboration value.
    6. Outreach - DM (15-30 words): Write a punchy Instagram/DM pitch.
    
    FORMAT YOUR RESPONSE AS JSON:
    {{
        "segment": "...",
        "vibe": "...",
        "fit_score": 8,
        "collab_type": "...",
        "email_pitch": "...",
        "dm_pitch": "..."
    }}
    """

    try:
        response = model.generate_content(prompt)
        text = response.text.strip()
        if text.startswith("```json"):
            text = text[7:-3].strip()
        elif text.startswith("```"):
            text = text[3:-3].strip()
        
        import json
        return json.loads(text)
    except Exception as e:
        print(f"Error in Gemini analysis: {e}")
        return {
            "segment": "Unknown",
            "vibe": "N/A",
            "fit_score": 0,
            "collab_type": "N/A",
            "email_pitch": "Error generating pitch",
            "dm_pitch": "Error generating pitch"
        }

if __name__ == "__main__":
    sample_creator = {
        "platform": "youtube",
        "title": "Beauty with Anjali",
        "snippet": "Top skincare tips for Indian skin types. Affordable routines.",
        "recent_videos": ["My Summer Skincare Routine", "Top 5 Sunscreens in India"],
        "description": "Helping you find the best beauty products in India."
    }
    sample_brand = "A new D2C brand specializing in organic, chemical-free sunscreens for the Indian market."
    
    analysis = analyze_influencer(sample_creator, sample_brand)
    import json
    print(json.dumps(analysis, indent=2))
