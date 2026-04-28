import io
import re
import time
import PyPDF2
import spacy
import streamlit as st


# =========================
# 🍎 APPLE BEIGE UI THEME
# =========================
STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, .stApp {
    background: radial-gradient(circle at top, #f7f2ea, #e9dfcf);
    font-family: 'Inter', sans-serif;
    color: #2b2b2b;
}

.block-container {
    padding-top: 2rem;
}

/* CARD */
.card {
    background: rgba(255, 255, 255, 0.65);
    border: 1px solid rgba(120, 100, 80, 0.12);
    border-radius: 22px;
    padding: 20px;
    margin-bottom: 16px;
    box-shadow: 0 20px 40px rgba(0,0,0,0.08);
    backdrop-filter: blur(10px);
}

/* HEADINGS */
h1, h2, h3 {
    color: #2d2320;
    font-weight: 600;
}

/* SKILLS */
.skill {
    display:inline-block;
    padding:7px 12px;
    margin:4px;
    border-radius:999px;
    background: linear-gradient(135deg, #f3eadc, #e7dcc9);
    border: 1px solid rgba(120, 100, 80, 0.15);
    font-size:13px;
}

/* SCORE BAR */
.score-bar {
    height: 16px;
    background: rgba(0,0,0,0.06);
    border-radius: 999px;
    overflow: hidden;
}

.score-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #b08b5b, #7a5a3a);
    transition: width 1s ease-in-out;
}

/* BUTTON */
.stButton>button {
    background: linear-gradient(135deg, #b08b5b, #7a5a3a);
    color: white;
    border-radius: 12px;
    border: none;
    padding: 10px 16px;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background: #f3eadc !important;
}
</style>
"""


# =========================
# 🧹 CLEAN TEXT
# =========================
def clean_text(text):
    text = re.sub(r'\S+@\S+', '', text)
    text = re.sub(r'http\S+', '', text)
    text = re.sub(r'\+?\d[\d\s\-]{8,}', '', text)
    return text


# =========================
# 📄 PDF TEXT EXTRACTION
# =========================
def extract_text(file, progress=None):
    reader = PyPDF2.PdfReader(io.BytesIO(file.read()))
    text = []

    for i, page in enumerate(reader.pages):
        text.append(page.extract_text() or "")
        if progress:
            progress(int((i + 1) / len(reader.pages) * 100))
        time.sleep(0.01)

    return clean_text("\n".join(text))


# =========================
# 🧠 SKILLS EXTRACTION
# =========================
SKILL_DB = [
    "python","java","c++","c#","javascript","html","css",
    "machine learning","deep learning","nlp",
    "pandas","numpy","tensorflow","pytorch",
    "flask","django","fastapi","react",
    "sql","excel","power bi","tableau",
    "docker","aws","git","linux"
]


def extract_skills(text):
    text = text.lower()
    return sorted({s.upper() for s in SKILL_DB if s in text})


# =========================
# 💼 EXPERIENCE (FIXED)
# =========================
def extract_experience(text):
    lines = text.split("\n")

    projects = []
    buffer = ""

    keywords = [
        "app", "system", "project", "model",
        "prediction", "recognition", "flask", "website"
    ]

    for line in lines:
        l = line.strip()

        if len(l) < 5:
            continue
        if any(x in l.lower() for x in ["email", "address", "phone", "@"]):
            continue

        if any(k in l.lower() for k in keywords):
            if buffer:
                projects.append(buffer.strip())
            buffer = l
        else:
            if buffer:
                buffer += " " + l

    if buffer:
        projects.append(buffer.strip())

    # clean noise
    clean_projects = []
    for p in projects:
        p = re.sub(r"\s+", " ", p)
        if len(p) > 40:
            clean_projects.append(p)

    return clean_projects[:6]


# =========================
# 🎓 EDUCATION (CLEAN)
# =========================
def extract_education(text):
    edu = []

    for line in text.split("\n"):
        l = line.strip()

        if len(l) < 10:
            continue
        if any(x in l.lower() for x in ["email", "address", "phone", "@"]):
            continue

        if re.search(r"(university|college|school|bs|bachelor|hssc|ssc|matric)", l, re.I):
            edu.append(l)

    return list(dict.fromkeys(edu))[:5]


# =========================
# 📊 SCORE CALCULATION
# =========================
def score(skills, exp, edu):
    return min(100,
        len(skills)*3 +
        len(exp)*5 +
        (20 if edu else 0)
    )


# =========================
# 🚀 UI
# =========================
def main():
    st.set_page_config(layout="wide")
    st.markdown(STYLE, unsafe_allow_html=True)

    st.title("🚀 AI Resume ATS Analyzer")

    file = st.file_uploader("Upload Resume PDF", type=["pdf"])
    if not file:
        return

    progress = st.progress(0)
    text = extract_text(file, lambda p: progress.progress(p))

    try:
        nlp = spacy.load("en_core_web_sm")
    except:
        st.error("Run: python -m spacy download en_core_web_sm")
        return

    skills = extract_skills(text)
    exp = extract_experience(text)
    edu = extract_education(text)

    s = score(skills, exp, edu)

    # ================= SCORE =================
    st.subheader(f"🎯 Resume Score: {s}/100")

    st.markdown(f"""
    <div class="card">
        <div class="score-bar">
            <div class="score-fill" style="width:{s}%"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    # LEFT SIDE
    with col1:
        st.write("### 🧠 Skills")
        st.markdown('<div class="card">', unsafe_allow_html=True)
        for sk in skills:
            st.markdown(f"<span class='skill'>{sk}</span>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.write("### 💼 Projects & Experience")
        st.markdown('<div class="card">', unsafe_allow_html=True)

        if exp:
            for i, e in enumerate(exp, 1):
                st.markdown(f"""
                <div style="padding:10px;margin-bottom:10px;border-left:3px solid #b08b5b;">
                    <b>Project {i}</b><br>
                    <span style="font-size:13px;">{e}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.write("No experience detected")

        st.markdown("</div>", unsafe_allow_html=True)

    # RIGHT SIDE
    with col2:
        st.write("### 🎓 Education")
        st.markdown('<div class="card">', unsafe_allow_html=True)
        for e in edu:
            st.write("•", e)
        st.markdown("</div>", unsafe_allow_html=True)

        st.write("### 💡 Suggestions")
        st.markdown('<div class="card">', unsafe_allow_html=True)

        if len(skills) < 5:
            st.write("• Add more technical skills (Python, ML, Cloud, Tools)")
        elif len(skills) < 10:
            st.write("• Good skills base — try adding advanced tools")

        if not exp:
            st.write("• Add structured project descriptions with technologies")

        if not edu:
            st.write("• Clearly mention degree, institute, and year")

        st.write("• Keep projects result-oriented (what + tech + impact)")
        st.write("• Use bullet points instead of paragraphs for ATS")

        st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()