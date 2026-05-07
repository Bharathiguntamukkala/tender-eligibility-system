
def evaluate_company(cond, comp):
    score = 0
    reasons = []
    rejected = False

    if "turnover" in cond:
        if comp["turnover"] < cond["turnover"]:
            rejected = True
            reasons.append(" Turnover too low (mandatory condition failed)")

    if rejected:
        return {
            "name": comp["name"],
            "score": 0,
            "result": "REJECTED",
            "confidence": 0.0,
            "reasons": reasons
        }


    if "turnover" in cond:
        if comp["turnover"] >= cond["turnover"]:
            score += 30
            reasons.append("Turnover meets requirement")
        else:
            reasons.append(" Low turnover")

   
    if "experience" in cond:
        if comp["experience"] >= cond["experience"]:
            score += 30
            reasons.append(" Experience meets requirement")
        else:
            reasons.append(" Low experience")

  
    if "projects" in cond:
        if comp["projects"] >= cond["projects"]:
            score += 20
            reasons.append(" Enough projects completed")
        else:
            reasons.append(" Not enough projects")

    
    if cond.get("iso"):
        if comp["iso"]:
            score += 20
            reasons.append("ISO certification available")
        else:
            reasons.append(" ISO certification missing")

   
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



def evaluate_companies(cond, companies):
    results = []

    for comp in companies:
        results.append(evaluate_company(cond, comp))

    results = sorted(results, key=lambda x: x["score"], reverse=True)

    return results