import streamlit as st
import pandas as pd
from scraper import discover_influencers, enrich_influencer_data
from processor import analyze_influencer
from outreach import send_email, send_instagram_dm
import time

st.set_page_config(page_title="Influencer Discovery AI", layout="wide")

# Custom CSS for premium look
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #ff4b4b;
        color: white;
    }
    .creator-card {
        padding: 20px;
        border-radius: 10px;
        background-color: #1e2130;
        margin-bottom: 20px;
        border: 1px solid #3d4461;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🚀 Real-Time Influencer Discovery & Outreach")
st.subheader("Automated Micro-Influencer Intelligence for Modern Brands")

# Sidebar for controls
with st.sidebar:
    st.header("⚙️ Configuration")
    industry = st.selectbox("Industry", ["Education", "Beauty", "Fintech", "Lifestyle", "SaaS", "D2C"])
    platform = st.radio("Platform", ["YouTube", "Instagram"])
    follower_min = st.number_input("Min Followers", value=5000)
    follower_max = st.number_input("Max Followers", value=100000)
    
    st.divider()
    brand_context = st.text_area("Brand Context", 
        placeholder="e.g., A startup providing Olympiad prep courses for Indian students.")

# Search section
keyword = st.text_input("Enter Search Keyword", placeholder="e.g., Olympiad preparation, Skincare routine India")

if st.button("🔍 Discover Influencers"):
    if not keyword:
        st.warning("Please enter a keyword first.")
    elif not brand_context:
        st.warning("Please provide brand context for scoring.")
    else:
        with st.spinner(f"Searching for {keyword} influencers in India..."):
            # 1. Discovery
            raw_influencers = discover_influencers(keyword, platform=platform.lower(), count=10)
            
            if not raw_influencers:
                st.error("No influencers found for this keyword. Try another!")
            else:
                st.session_state.influencers = raw_influencers
                st.success(f"Found {len(raw_influencers)} potential creators!")

# Display Results
if 'influencers' in st.session_state:
    st.divider()
    
    for idx, inf in enumerate(st.session_state.influencers):
        with st.container():
            # Enrichment & Analysis
            if 'enriched_data' not in inf:
                with st.spinner(f"Analyzing {inf['link']}..."):
                    enriched = enrich_influencer_data(inf)
                    analysis = analyze_influencer(enriched, brand_context)
                    inf.update(enriched)
                    inf['analysis'] = analysis
                    inf['enriched_data'] = True

            col1, col2 = st.columns([1, 2])
            
            with col1:
                st.markdown(f"### {inf.get('title', 'Unknown Creator')}")
                st.write(f"**Platform:** {inf['platform'].capitalize()}")
                st.write(f"**Followers:** {inf.get('follower_count', '5K-100K (Est.)')}")
                st.write(f"**Niche:** {inf['analysis'].get('segment', 'N/A')}")
                st.write(f"**Fit Score:** {inf['analysis'].get('fit_score', 0)}/10")
                st.success(f"**Strategy:** {inf['analysis'].get('collab_type', 'N/A')}")
                st.link_button("View Profile", inf['link'])

            with col2:
                st.info(f"**Vibe:** {inf['analysis'].get('vibe', 'N/A')}")
                
                tab1, tab2 = st.tabs(["📧 Email Pitch", "💬 Instagram DM"])
                
                with tab1:
                    email_body = st.text_area("Draft Email", inf['analysis'].get('email_pitch', ''), key=f"email_{idx}", height=150)
                    target_email = st.text_input("Creator Email", placeholder="email@example.com", key=f"target_email_{idx}")
                    if st.button("Send Email", key=f"send_email_{idx}"):
                        if not target_email:
                            st.error("Please enter a destination email.")
                        else:
                            success, msg = send_email(target_email, f"Collaboration Inquiry from {industry} Brand", email_body)
                            if success: st.success(msg)
                            else: st.error(msg)
                
                with tab2:
                    dm_body = st.text_area("Draft DM", inf['analysis'].get('dm_pitch', ''), key=f"dm_{idx}", height=100)
                    if st.button("Send DM", key=f"send_dm_{idx}"):
                        username = inf['link'].split("/")[-1] if "instagram" in inf['link'] else ""
                        if not username:
                            st.error("Could not extract username from link.")
                        else:
                            success, msg = send_instagram_dm(username, dm_body)
                            if success: st.success(msg)
                            else: st.error(msg)

st.markdown("---")
st.caption("Powered by Gemini 1.5 Flash & Serper.dev")
