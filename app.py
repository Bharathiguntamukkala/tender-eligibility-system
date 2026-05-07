from numpy import conj
import streamlit as st
import pdfplumber
import re


def extract_text(file):
    text = ""

    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            text += (page_text or "") + "\n"

    return text


def preprocess(text):
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text


def extract_conditions(text):
    cond = {}

    
    match = re.search(r"turnover.*?(\d+(?:\.\d+)?)\s*(crore|lakh|lac)", text)
    if match:
        num = float(match.group(1))
        unit = match.group(2)

        if unit == "crore":
            num *= 10000000
        elif unit in ["lakh", "lac"]:
            num *= 100000

        cond["turnover"] = num

    
    match = re.search(r"(\d+)\s*(year|years|yrs).*experience", text)
    if match:
        cond["experience"] = int(match.group(1))

    proj_patterns = [
        r"(?:at least|minimum)\s*(\d+)\s*(?:similar\s*)?(?:projects|project)",
        r"(\d+)\s*(?:similar\s*)?(?:projects|project)"
    ]

    for pattern in proj_patterns:
        match = re.search(pattern, text)
        if match:
            cond["projects"] = int(match.group(1))
            break

    
    cond["iso"] = bool(re.search(r"iso\s*\d{3,5}", text))

    
    cond["mse"] = bool(re.search(r"\b(msme|mse)\b", text))

    return cond   
    
   

def evaluate(cond, comp):
    score = 0
    reasons = []

    
    if "turnover" in cond and comp["turnover"] < cond["turnover"]:
        return {
            "name": comp["name"],
            "score": 0,
            "result": "REJECTED",
            "confidence": 0.0,
            "reasons": [" Turnover too low"]
        }

    
    if "turnover" in cond:
        if comp["turnover"] >= cond["turnover"]:
            score += 30
            reasons.append(" Turnover OK")
        else:
            reasons.append(" Low turnover")

    
    if "experience" in cond:
        if comp["experience"] >= cond["experience"]:
            score += 30
            reasons.append("✔ Experience OK")
        else:
            reasons.append(" Low experience")

  
    if "projects" in cond:
        if comp["projects"] >= cond["projects"]:
            score += 20
            reasons.append(" Projects OK")
        else:
            reasons.append(" Low projects")

   
    if cond.get("iso"):
        if comp["iso"]:
            score += 20
            reasons.append(" ISO available")
        else:
            reasons.append(" ISO missing")

   
    if score >= 80:
        result = "HIGHLY ELIGIBLE"
    elif score >= 60:
        result = "ELIGIBLE"
    else:
        result = "LOW MATCH"

    
    confidence = round(score / 100, 2)

    return {
        "name": comp["name"],
        "score": score,
        "result": result,
        "confidence": confidence,
        "reasons": reasons
    }


companies = [
    {
        "name": "TechNova Infrastructure Pvt Ltd",
        "turnover": 12000000,
        "experience": 5,
        "iso": True,
        "projects": 4,
        "mse": False
    },
    {
        "name": "Apex Smart Systems",
        "turnover": 8000000,
        "experience": 4,
        "iso": True,
        "projects": 3,
        "mse": True
    },
    {
        "name": "UrbanGrid Solutions",
        "turnover": 5000000,
        "experience": 2,
        "iso": False,
        "projects": 1,
        "mse": False
    },
    {
        "name": "Global InfraTech Ltd",
        "turnover": 15000000,
        "experience": 7,
        "iso": True,
        "projects": 5,
        "mse": False
    }
]


st.title("Tender Eligibility System")

uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

if uploaded_file:
    text = extract_text(uploaded_file)
    text = preprocess(text)

    cond = extract_conditions(text)

    st.subheader(" Extracted Conditions")
    st.write(cond)

    results = []
    for comp in companies:
        results.append(evaluate(cond, comp))

    results = sorted(
    results,
    key=lambda x: (
        x["score"],
        next(c["experience"] for c in companies if c["name"] == x["name"]),
        next(c["projects"] for c in companies if c["name"] == x["name"])
    ),
    reverse=True
)

   
    st.subheader(" Top 3 Companies")
    top3 = results[:3]

    for i, comp in enumerate(top3, start=1):
        st.write(f"{i}. {comp['name']} → {comp['score']} ({comp['result']})")

    st.subheader(" Company Ranking")

    for comp in results:
        st.write(f"### {comp['name']} - {comp['result']} ({comp['score']})")
        st.write(f"Confidence: {comp['confidence']}")

        for r in comp["reasons"]:
            st.write(f"- {r}")

        st.progress(comp["score"] / 100)

    
    st.subheader(" Best Company")

    best = results[0]

    st.write(f"{best['name']} selected because:")

    for r in best["reasons"]:
        st.write(f" {r}")

    st.subheader("omparison Insight")

    if len(results) >= 2:
        best = results[0]
        second = results[1]

    
    best_comp = next(c for c in companies if c["name"] == best["name"])
    second_comp = next(c for c in companies if c["name"] == second["name"])

    st.write(f"Why {best['name']} is better than {second['name']}:")

   
    if best_comp["experience"] > second_comp["experience"]:
        st.write(f" Higher experience ({best_comp['experience']} vs {second_comp['experience']})")

    if best_comp["projects"] > second_comp["projects"]:
        st.write(f" More projects ({best_comp['projects']} vs {second_comp['projects']})")

   
    if best_comp["turnover"] > second_comp["turnover"]:
        st.write(f" Higher turnover")

    
    if best_comp["iso"] and not second_comp["iso"]:
        st.write(" Has ISO certification while other does not")