import re
import json

FIELDS = {
    "policy_number": r"POLICY NUMBER[:\s]*(.+)?",
    "policyholder_name": r"POLICYHOLDER NAME[:\s]*(.+)?",
    "effective_dates": r"EFFECTIVE DATES[:\s]*(.+)?",

    "date": r"DATE OF LOSS[:\s]*(.+)?",
    "time": r"TIME[:\s]*(.+)?",
    "location": r"LOCATION[:\s]*(.+)?",
    "description": r"DESCRIBE DAMAGE[:\s]*(.+)?",

    "claimant": r"CLAIMANT[:\s]*(.+)?",
    "third_parties": r"THIRD PARTIES[:\s]*(.+)?",
    "contact_details": r"CONTACT[:\s]*(.+)?",

    "asset_type": r"ASSET TYPE[:\s]*(.+)?",
    "asset_id": r"ASSET ID[:\s]*(.+)?",
    "estimated_damage": r"ESTIMATE AMOUNT[:\s]*(.+)?",

    "claim_type": r"(?:CLAIM TYPE|LINE OF BUSINESS)[:\s]*(.+)?",
    "attachments": r"ATTACHMENTS[:\s]*(.+)?",
    "initial_estimate": r"INITIAL ESTIMATE[:\s]*(.+)?",
}

def extract_fields(text):
    data = {}
    for key, pattern in FIELDS.items():
        match = re.search(pattern, text, re.IGNORECASE)
        data[key] = match.group(1).strip() if match and match.group(1) else None
    return data

def route_claim(fields):
    mandatory = [
        "policy_number",
        "date",
        "description",
        "estimated_damage",
        "claim_type"
    ]

    missing = [m for m in mandatory if not fields.get(m)]

    if missing:
        return "Manual Review", "Mandatory fields missing", missing

    desc = fields["description"].lower()

    if any(w in desc for w in ["fraud", "staged", "inconsistent"]):
        return "Investigation Flag", "Fraud keywords detected", []

    if fields["claim_type"].lower() == "injury":
        return "Specialist Queue", "Injury claim", []

    damage_text = fields["estimated_damage"]
    damage_numbers = re.sub(r"[^\d]", "", damage_text or "")

    if not damage_numbers:
        return "Manual Review", "Invalid damage amount", ["estimated_damage"]

    damage = int(damage_numbers)

    if damage < 25000:
        return "Fast-track", "Low damage amount", []

    return "Normal Processing", "Standard claim", []

def run_agent(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()

    fields = extract_fields(text)
    route, reason, missing = route_claim(fields)

    output = {
        "extractedFields": fields,
        "missingFields": missing,
        "recommendedRoute": route,
        "reasoning": reason
    }

    print(json.dumps(output, indent=2))

if __name__ == "__main__":
    run_agent("fnol.txt")

