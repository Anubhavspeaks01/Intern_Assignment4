import requests
import os
import json
import yt_dlp
from dotenv import load_dotenv

load_dotenv()

SERPER_API_KEY = os.getenv("SERPER_API_KEY")

def discover_influencers(keyword, platform="youtube", region="India", count=10):
    """
    Uses Serper.dev to find profile links based on keyword and platform.
    """
    if not SERPER_API_KEY:
        print("Error: SERPER_API_KEY not found in .env")
        return []

    url = "https://google.serper.dev/search"
    
    # Specific query patterns for discovery
    if platform == "youtube":
        query = f'site:youtube.com/c/ OR site:youtube.com/user/ "{keyword}" "{region}"'
    elif platform == "instagram":
        query = f'site:instagram.com "{keyword}" "{region}" influencer'
    else:
        query = f'"{keyword}" "{region}" {platform}'

    payload = json.dumps({
        "q": query,
        "num": count
    })
    headers = {
        'X-API-KEY': SERPER_API_KEY,
        'Content-Type': 'application/json'
    }

    response = requests.request("POST", url, headers=headers, data=payload)
    results = response.json()

    influencers = []
    for result in results.get("organic", []):
        link = result.get("link")
        title = result.get("title")
        snippet = result.get("snippet")
        
        # Basic filtering to ensure it looks like a profile
        if platform == "youtube" and ("/c/" in link or "/user/" in link or "/@" in link):
            influencers.append({"link": link, "title": title, "snippet": snippet, "platform": "youtube"})
        elif platform == "instagram" and "instagram.com/" in link and not any(x in link for x in ["/p/", "/reels/", "/explore/"]):
            influencers.append({"link": link, "title": title, "snippet": snippet, "platform": "instagram"})
            
    return influencers

def get_youtube_metadata(url):
    """
    Extracts subscriber count and latest content signals using yt-dlp.
    """
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            # Note: subscriber_count might be hidden or missing in flat extract
            # We try to get as much as possible
            return {
                "channel": info.get("channel") or info.get("uploader"),
                "subscriber_count": info.get("subscriber_count", "Unknown"),
                "description": info.get("description", ""),
                "recent_videos": [v.get("title") for v in info.get("entries", [])[:3]] if "entries" in info else []
            }
    except Exception as e:
        print(f"Error extracting YouTube metadata for {url}: {e}")
        return None

def enrich_influencer_data(influencer):
    """
    Adds stats and context to a discovered influencer.
    """
    if influencer["platform"] == "youtube":
        stats = get_youtube_metadata(influencer["link"])
        if stats:
            influencer.update(stats)
            # Normalize subscriber count to number if possible
            if isinstance(influencer["subscriber_count"], (int, float)):
                influencer["follower_count"] = influencer["subscriber_count"]
            else:
                influencer["follower_count"] = 0 # Fallback
    
    # Instagram enrichment is harder without account-specific scraping
    # We can use the snippet from Serper as a fallback for niche/bio
    return influencer

if __name__ == "__main__":
    # Quick test
    test_influencers = discover_influencers("skincare", platform="youtube", count=5)
    for inf in test_influencers:
        enriched = enrich_influencer_data(inf)
        print(json.dumps(enriched, indent=2))
