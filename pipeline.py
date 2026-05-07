import json
from extractor import extract_text, preprocess_text, hybrid_extract
from evaluator import evaluate_companies
from utils import normalize_conditions


def run_system(pdf_file, companies_file):
   
    raw_text = extract_text(pdf_file)

  
    clean_text = preprocess_text(raw_text)

    conditions = hybrid_extract(clean_text)

   
    conditions = normalize_conditions(conditions)

    with open(companies_file) as f:
        companies = json.load(f)

  
    results = evaluate_companies(conditions, companies)

    return {
        "conditions": conditions,
        "results": results,
        "best": results[0] if results else None
    }