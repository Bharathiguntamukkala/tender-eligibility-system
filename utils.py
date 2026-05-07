def normalize_conditions(cond):
    def convert(num, unit):
        if unit in ["lakh", "lac"]:
            return num * 100000
        elif unit == "crore":
            return num * 10000000
        return num

    if "turnover" in cond and isinstance(cond["turnover"], tuple):
        num, unit = cond["turnover"]
        cond["turnover"] = convert(num, unit)

    return cond