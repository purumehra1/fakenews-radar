import streamlit as st
import re
import requests
from urllib.parse import urlparse

st.set_page_config(page_title="FakeNews Radar", page_icon="🌍", layout="centered")
st.title("🌍 FakeNews Radar")
st.caption("Paste any news article or URL — AI scores its credibility and flags misinformation signals.")

MANIPULATIVE_PATTERNS = [
    r'\b(BREAKING|EXCLUSIVE|SHOCKING|EXPOSED|LEAKED|BOMBSHELL|MUST READ)\b',
    r'\b(they don.t want you to know|mainstream media|deep state|globalist)\b',
    r'\b(wake up|sheeple|open your eyes|do your research)\b',
    r'[!]{2,}',
    r'[A-Z]{5,}',
]

UNRELIABLE_DOMAINS = ['infowars','naturalnews','beforeitsnews','worldnewsdailyreport','empirenews']
RELIABLE_DOMAINS   = ['reuters','bbc','apnews','theguardian','npr','nytimes','thehindu','ndtv']

def extract_text_from_url(url):
    try:
        from bs4 import BeautifulSoup
        headers = {'User-Agent': 'Mozilla/5.0'}
        r = requests.get(url, headers=headers, timeout=8)
        soup = BeautifulSoup(r.text, 'html.parser')
        paras = soup.find_all('p')
        return ' '.join(p.get_text() for p in paras[:20])
    except Exception as e:
        return ""

def check_source_reputation(url):
    domain = urlparse(url).netloc.lower()
    for d in UNRELIABLE_DOMAINS:
        if d in domain: return 20, "Known unreliable source"
    for d in RELIABLE_DOMAINS:
        if d in domain: return 90, "Established reputable source"
    return 55, "Source reputation unknown"

def analyze_text(text):
    flags = []
    manipulative_count = 0
    for pattern in MANIPULATIVE_PATTERNS:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            manipulative_count += len(matches)
            flags.append(f"Manipulative language: '{matches[0]}'")

    # Emotional language score
    emotional_words = ['outrage','disgust','fury','panic','terror','crisis','catastrophe','disaster']
    emotional_count = sum(1 for w in emotional_words if w in text.lower())

    # Credibility indicators
    has_quotes    = '"' in text or "'" in text
    has_numbers   = bool(re.search(r'\d+%|\d+ percent|\$\d+', text))
    has_attribution = any(w in text.lower() for w in ['according to','said','stated','reported','confirmed'])
    word_count    = len(text.split())

    score = 65
    if manipulative_count > 5: score -= 25
    elif manipulative_count > 2: score -= 12
    if emotional_count > 4: score -= 10
    if has_quotes:       score += 8
    if has_numbers:      score += 7
    if has_attribution:  score += 10
    if word_count > 400: score += 5

    score = max(5, min(95, score))

    if score >= 70: verdict = "✅ Likely Credible"
    elif score >= 45: verdict = "⚠️ Mixed Signals — Verify"
    else: verdict = "🚨 Low Credibility — Likely Misleading"

    return score, verdict, flags, emotional_count

mode = st.radio("Input type", ["📋 Paste Text", "🔗 Paste URL"], horizontal=True)

text = ""
url_score, url_note = 55, ""

if mode == "📋 Paste Text":
    text = st.text_area("Paste the article text here", height=200, placeholder="Paste news article content...")
elif mode == "🔗 Paste URL":
    url = st.text_input("Paste article URL", placeholder="https://example.com/article")
    if url:
        url_score, url_note = check_source_reputation(url)
        with st.spinner("Fetching article..."):
            text = extract_text_from_url(url)
        if text:
            st.success(f"Article fetched ({len(text.split())} words)")
        else:
            st.warning("Could not fetch article text. Paste text manually.")

if text and len(text.split()) > 20:
    with st.spinner("Analyzing..."):
        score, verdict, flags, emotional = analyze_text(text)
        if url_note:
            score = int((score + url_score) / 2)

    st.divider()
    col1, col2 = st.columns(2)
    col1.metric("Credibility Score", f"{score}/100")
    color = "green" if score >= 70 else "orange" if score >= 45 else "red"
    col2.markdown(f"**Verdict:** :{color}[{verdict}]")

    st.progress(score, text="Credibility")
    if url_note:
        st.info(f"Source Check: {url_note}")

    if flags:
        st.subheader("🚩 Red Flags Detected")
        for f in flags[:5]:
            st.error(f)
    else:
        st.success("✅ No major manipulation patterns detected")

    if emotional > 2:
        st.warning(f"⚠️ High emotional language detected ({emotional} indicators) — may be designed to provoke reaction")

    st.subheader("💡 Recommendations")
    st.write("1. Cross-check with Reuters, BBC, or AP News")
    st.write("2. Search the headline on Google News for other sources")
    st.write("3. Check fact-checking sites: factcheck.org, snopes.com, altnews.in (India)")
    st.write("4. Look for primary sources and official statements cited")

st.divider()
st.caption("Built by Puru Mehra | github.com/purumehra1/fakenews-radar")
