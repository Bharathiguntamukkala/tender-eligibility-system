import pdfplumber
import re

try:
    import pytesseract
    OCR_AVAILABLE = True
except:
    OCR_AVAILABLE = False


def preprocess_text(text):
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text


def extract_conditions(text):
    cond = {}

    turnover_patterns = [
        r"turnover.*?(\d+(?:\.\d+)?)\s*(crore|lakh|lac)",
        r"average.*?turnover.*?(\d+(?:\.\d+)?)\s*(crore|lakh|lac)",
        r"annual turnover.*?(\d+(?:\.\d+)?)\s*(crore|lakh|lac)"
    ]

    for pattern in turnover_patterns:
        match = re.search(pattern, text)
        if match:
            num = float(match.group(1))
            unit = match.group(2)

            if unit == "crore":
                num *= 10000000
            elif unit in ["lakh", "lac"]:
                num *= 100000

            cond["turnover"] = num
            break


    exp_patterns = [
        r"minimum\s*(\d+)\s*(years|year|yrs).*experience",
        r"at least\s*(\d+)\s*(years|year|yrs).*experience",
        r"(\d+)\s*(years|year|yrs).*experience"
    ]

    for pattern in exp_patterns:
        match = re.search(pattern, text)
        if match:
            cond["experience"] = int(match.group(1))
            break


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
def hybrid_extract(text):
    """
    Now uses improved extraction directly
    """
    return extract_conditions(text)