import streamlit as st
import joblib
import re
import string
import pandas as pd
import os
from dotenv import load_dotenv
from google import genai

# ==============================
# PAGE CONFIG
# ==============================
st.set_page_config(
    page_title="The Daily Lens",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="collapsed"  # sidebar not needed now
)

# ==============================
# CUSTOM CSS – NEWSPAPER THEME
# ==============================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Crimson+Text:ital,wght@0,400;0,600;1,400&family=Playfair+Display:wght@700;900&display=swap');

    /* Overall background – warm paper */
    .stApp {
        background-color: #fcf9f4;
        background-image: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23d9d0c0' fill-opacity='0.15'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
        font-family: 'Crimson Text', Georgia, serif;
        color: #2c3e50;
    }

    /* Masthead */
    .masthead {
        text-align: center;
        padding: 1.5rem 0 0.5rem 0;
        margin-bottom: 1rem;
        border-bottom: 3px double #1e2b37;
    }
    .masthead h1 {
        font-family: 'Playfair Display', serif;
        font-weight: 900;
        font-size: 4rem;
        letter-spacing: -0.5px;
        color: #1e2b37;
        margin-bottom: 0;
        line-height: 1.2;
        text-transform: uppercase;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.05);
    }
    .masthead .tagline {
        font-style: italic;
        color: #4a5b6b;
        font-size: 1.1rem;
        border-top: 1px solid #b0a28a;
        display: inline-block;
        padding-top: 0.3rem;
        margin-top: 0.2rem;
    }

    /* Cards – news clipping style */
    .news-card {
        background: white;
        border-radius: 4px;
        padding: 2rem;
        margin: 1.5rem 0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        border-left: 6px solid #b33c2f;
        transition: box-shadow 0.2s ease, transform 0.2s ease;
    }
    .news-card:hover {
        box-shadow: 0 12px 24px rgba(0,0,0,0.12);
        transform: translateY(-2px);
    }
    .news-card h2, .news-card h3 {
        font-family: 'Playfair Display', serif;
        font-weight: 700;
        color: #1e2b37;
        margin-top: 0;
        border-bottom: 1px dashed #d4c9bc;
        padding-bottom: 0.5rem;
    }

    /* Tabs – newspaper sections */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
        background-color: transparent;
        border-bottom: 2px solid #1e2b37;
    }
    .stTabs [data-baseweb="tab"] {
        background: #e8e2d9;
        border-radius: 8px 8px 0 0;
        padding: 0.75rem 2rem;
        font-family: 'Playfair Display', serif;
        font-weight: 600;
        color: #1e2b37;
        border: 1px solid #c0b6a8;
        border-bottom: none;
        margin-right: 4px;
        transition: background 0.2s;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background: #d9d0c0;
    }
    .stTabs [aria-selected="true"] {
        background: white !important;
        border-bottom: 2px solid white;
        transform: translateY(2px);
        color: #b33c2f;
        font-weight: 700;
    }

    /* Buttons – classic, high contrast */
    .stButton > button {
        background: white;
        border: 2px solid #1e2b37;
        border-radius: 40px;
        color: #1e2b37;
        font-family: 'Crimson Text', serif;
        font-weight: 600;
        font-size: 1.1rem;
        padding: 0.4rem 2.5rem;
        transition: all 0.2s ease;
        box-shadow: 0 2px 6px rgba(0,0,0,0.05);
    }
    .stButton > button:hover {
        background: #1e2b37;
        color: white;
        border-color: #1e2b37;
        box-shadow: 0 6px 12px rgba(30,43,55,0.3);
        transform: translateY(-2px);
    }

    /* Inputs – warm, cohesive */
    .stTextInput > div > div > input,
    .stTextArea textarea,
    .stSelectbox > div > div > select {
        border-radius: 40px;
        border: 1px solid #b0a28a;
        padding: 0.75rem 1.5rem;
        font-family: 'Crimson Text', serif;
        font-size: 1.1rem;
        background: #fffbf7;
        color: #1e2b37;
        transition: border 0.2s, box-shadow 0.2s;
    }
    .stTextInput > div > div > input:focus,
    .stTextArea textarea:focus,
    .stSelectbox > div > div > select:focus {
        border-color: #1e2b37;
        box-shadow: 0 0 0 2px rgba(30,43,55,0.2);
        outline: none;
    }
    .stTextInput > div > div > input::placeholder,
    .stTextArea textarea::placeholder {
        color: #a09280;
        font-style: italic;
    }

    /* Confidence result badges – clear and bold */
    .result-badge {
        display: inline-block;
        padding: 0.5rem 1.5rem;
        border-radius: 40px;
        font-weight: 700;
        font-size: 1.2rem;
        letter-spacing: 0.5px;
        color: white;
        margin: 1rem 0;
    }
    .result-badge.real {
        background: #1e7e34;
    }
    .result-badge.fake {
        background: #b33c2f;
    }

    /* Generated article – newspaper column style */
    .stCodeBlock pre {
        background: #fffbf7 !important;
        border: 1px solid #d4c9bc !important;
        border-left: 4px solid #b33c2f !important;
        border-radius: 4px !important;
        font-family: 'Crimson Text', Georgia, serif !important;
        font-size: 1.1rem !important;
        color: #1e2b37 !important;
        padding: 1.5rem !important;
        line-height: 1.6 !important;
        white-space: pre-wrap !important;
        box-shadow: inset 0 1px 3px rgba(0,0,0,0.05);
        margin-top: 1rem;
    }
    /* Copy button styling */
    .stCodeBlock button {
        background: #e8e2d9 !important;
        border: 1px solid #b0a28a !important;
        border-radius: 20px !important;
        color: #1e2b37 !important;
        font-size: 0.9rem !important;
        padding: 0.2rem 1rem !important;
        transition: all 0.2s;
    }
    .stCodeBlock button:hover {
        background: #d9d0c0 !important;
    }

    /* Footer */
    .footer {
        text-align: center;
        color: #6b5e4e;
        font-style: italic;
        margin: 3rem 0 1rem;
        padding-top: 1rem;
        border-top: 1px solid #d4c9bc;
        font-size: 0.95rem;
    }
</style>
""", unsafe_allow_html=True)

# ==============================
# LOAD API KEY
# ==============================
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    st.warning("⚠️ GEMINI_API_KEY not found. Generator will not work.")
else:
    client = genai.Client(api_key=API_KEY)

# ==============================
# LOAD MODEL (cached)
# ==============================
@st.cache_resource
def load_model():
    return joblib.load("/Users/anishsmac/Desktop/Fake_news_Detection/model.pkl")  # Update path if needed

Model = load_model()

# ==============================
# TEXT PREPROCESSING
# ==============================
def wordpre(text):
    text = text.lower()
    text = re.sub(r'\[.*?\]', '', text)
    text = re.sub("\\W", " ", text)
    text = re.sub(r'https?://\S+|www\.\S+', '', text)
    text = re.sub('<.*?>+', '', text)
    text = re.sub('[%s]' % re.escape(string.punctuation), '', text)
    text = re.sub('\n', '', text)
    text = re.sub(r'\w*\d\w*', '', text)
    return text

# ==============================
# DETECTION FUNCTION (original, no threshold)
# ==============================
def detect_news(text):
    processed = wordpre(text)
    txt_series = pd.Series([processed])
    pred = Model.predict(txt_series)[0]
    if hasattr(Model, "predict_proba"):
        proba = Model.predict_proba(txt_series)[0]
        confidence = max(proba) * 100
    else:
        confidence = 90.0
    return pred, confidence

# ==============================
# MASTHEAD
# ==============================
st.markdown("""
<div class="masthead">
    <h1>📰 THE DAILY LENS</h1>
    <div class="tagline">“Truth in every headline”</div>
</div>
""", unsafe_allow_html=True)

# Tabs
tab1, tab2 = st.tabs(["🧠 Generate Fake News", "🔍 Detect News"])

# ====================================================
# TAB 1 → GENAI GENERATOR
# ====================================================
with tab1:
    with st.container():
        st.markdown('<div class="news-card">', unsafe_allow_html=True)
        st.subheader("Compose a Fictional Article")
        
        col1, col2 = st.columns(2)
        with col1:
            topic = st.text_input("Topic", placeholder="e.g., Election results, Mars landing...")
        with col2:
            category = st.selectbox(
                "Category",
                ["Politics", "Technology", "Health", "Business", "Sports"]
            )
        country = st.text_input("Country", placeholder="e.g., USA, India, UK")
        
        col_gen, col_autodetect = st.columns(2)
        
        # ----- GENERATE ONLY -----
        with col_gen:
            if st.button("✒️ Generate Only", use_container_width=True):
                if not API_KEY:
                    st.error("API key missing.")
                elif not topic or not country:
                    st.warning("Please fill in both topic and country.")
                else:
                    with st.spinner("Writing your story..."):
                        prompt = f"""
Write a realistic fake news article.

Topic: {topic}
Category: {category}
Country: {country}

Requirements:
- Newspaper style headline
- Include fake quotes
- Include statistics
- 250–350 words
"""
                        try:
                            response = client.models.generate_content(
                                model="gemini-2.5-flash",
                                contents=prompt
                            )
                            article = response.text
                            st.markdown("### 📰 Generated Article")
                            st.code(article, language="text")
                        except Exception as e:
                            st.error(f"Generation failed: {e}")
        
        # ----- GENERATE + AUTO-DETECT -----
        with col_autodetect:
            if st.button("⚡ Generate & Detect", use_container_width=True):
                if not API_KEY:
                    st.error("API key missing.")
                elif not topic or not country:
                    st.warning("Please fill in both topic and country.")
                else:
                    with st.spinner("Generating and analyzing..."):
                        prompt = f"""
Write a realistic fake news article.

Topic: {topic}
Category: {category}
Country: {country}

Requirements:
- Newspaper style headline
- Include fake quotes
- Include statistics
- 250–350 words
"""
                        try:
                            response = client.models.generate_content(
                                model="gemini-2.5-flash",
                                contents=prompt
                            )
                            article = response.text
                            st.markdown("### 📰 Generated Article")
                            st.code(article, language="text")
                            
                            # Detect (original)
                            pred, confidence = detect_news(article)
                            
                            st.markdown("### 🔍 Detection Result")
                            badge_class = "real" if pred == 1 else "fake"
                            label = "REAL NEWS" if pred == 1 else "FAKE NEWS"
                            st.markdown(f'<div class="result-badge {badge_class}">{label} · {confidence:.2f}%</div>', unsafe_allow_html=True)
                        except Exception as e:
                            st.error(f"Process failed: {e}")
        st.markdown('</div>', unsafe_allow_html=True)

# ====================================================
# TAB 2 → DETECTOR
# ====================================================
with tab2:
    with st.container():
        st.markdown('<div class="news-card">', unsafe_allow_html=True)
        st.subheader("Verify a News Article")
        
        news_text = st.text_area("Paste article text here", height=200,
                                 placeholder="Paste the full article...")
        
        if st.button("🔍 Verify Authenticity", use_container_width=True):
            if news_text.strip() == "":
                st.warning("Please enter some text to analyze.")
            else:
                with st.spinner("Analyzing..."):
                    pred, confidence = detect_news(news_text)
                
                badge_class = "real" if pred == 1 else "fake"
                label = "REAL NEWS" if pred == 1 else "FAKE NEWS"
                st.markdown(f'<div class="result-badge {badge_class}">{label} · {confidence:.2f}%</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # ----- QUICK TEST EXAMPLES -----
    st.markdown('<div class="news-card">', unsafe_allow_html=True)
    st.subheader("📊 Quick Test Examples")
    
    real_news = """
The Reserve Bank of India kept the repo rate unchanged in its latest monetary policy review.
"""
    fake_news = """
NASA confirmed aliens will open restaurants in Mumbai next year.
"""

    col1, col2 = st.columns(2)
    with col1:
        if st.button("📄 Test REAL Example", use_container_width=True):
            pred, conf = detect_news(real_news)
            st.write(real_news)
            st.write("**Prediction:**", "✅ REAL" if pred == 1 else "❌ FAKE")
    with col2:
        if st.button("📄 Test FAKE Example", use_container_width=True):
            pred, conf = detect_news(fake_news)
            st.write(fake_news)
            st.write("**Prediction:**", "✅ REAL" if pred == 1 else "❌ FAKE")
    
    st.markdown('</div>', unsafe_allow_html=True)

# ==============================
# FOOTER
# ==============================
st.markdown('<div class="footer">📰 THE DAILY LENS · AI Fake News Generator & Detector · NLP + GenAI + Streamlit</div>', unsafe_allow_html=True)