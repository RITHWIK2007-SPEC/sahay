"""
assessment.py - the "brain" of Sahay (rule-based version, V1).

Every worrying fact about a household adds points. More points = higher
vulnerability. We also remember WHY points were added, so the result is
explainable (important for a viva!).
"""

class ValidationError(ValueError):
    """Raised when the submitted form has missing or impossible values."""

CHOICES = {
    "education":   {"school", "primary", "none"},
    "housing":     {"own", "rented", "temporary"},
    "electricity": {"yes", "no"},
    "water":       {"yes", "limited", "no"},
    "benefits":    {"yes", "no"},
}

def clean(data):
    """Check the raw form data and return it with correct types.
    Fixes the old bug: empty or negative values crashed the server."""
    if not isinstance(data, dict):
        raise ValidationError("No form data received.")

    def number(key, label, cast, minimum):
        try:
            value = cast(data[key])
        except (KeyError, TypeError, ValueError):
            raise ValidationError(f"{label} must be a number.")
        if value < minimum:
            raise ValidationError(f"{label} cannot be less than {minimum}.")
        return value

    out = {
        "members":  number("members", "Family members", int, 1),
        "earners":  number("earners", "Earning members", int, 0),
        "income":   number("income", "Monthly income", float, 0),
        "children": number("children", "Children", int, 0),
    }
    if out["earners"] > out["members"]:
        raise ValidationError("Earning members cannot be more than family members.")
    if out["children"] > out["members"]:
        raise ValidationError("Children cannot be more than family members.")

    for key, allowed in CHOICES.items():
        if data.get(key) not in allowed:
            raise ValidationError(f"Please choose a valid option for {key}.")
        out[key] = data[key]
    return out


def assess(data):
    data = clean(data)
    score = 0          # total points
    reasons = []       # human-readable reasons
    needs = set()      # kinds of help that may be useful

    members, earners = data["members"], data["earners"]
    children = data["children"]
    per_person = data["income"] / members   # fairer than total income

    # 1. Income (max 30 points)
    if per_person < 1500:
        score += 30; reasons.append("Very low income per person")
        needs.update(["Food assistance", "Employment / skill programs"])
    elif per_person < 3000:
        score += 18; reasons.append("Low income per person")
        needs.add("Employment / skill programs")
    elif per_person < 5000:
        score += 8

    # 2. Employment (max 15)
    if earners == 0:
        score += 15; reasons.append("No earning member in the household")
        needs.add("Employment / skill programs")
    elif members / earners >= 4:
        score += 8; reasons.append("One earner supports many people")

    # 3. Housing (max 15)
    if data["housing"] == "temporary":
        score += 15; reasons.append("Temporary / unsafe housing")
        needs.add("Housing assistance")
    elif data["housing"] == "rented":
        score += 5

    # 4. Basic services (max 20)
    if data["electricity"] == "no":
        score += 8; reasons.append("No electricity access")
    if data["water"] == "no":
        score += 12; reasons.append("No clean water access")
    elif data["water"] == "limited":
        score += 6; reasons.append("Limited clean water access")

    # 5. Children / education (max 10)
    if children > 0 and data["education"] == "none":
        score += 10; reasons.append("Children without education support")
        needs.add("Education support")
    elif children > 0 and data["education"] == "primary":
        score += 5
        needs.add("Education support")

    # 6. Existing benefits (max 10) - judged on the score so far, so it is
    #    clear this rule only applies to households already showing hardship.
    score_before_benefits = score
    if data["benefits"] == "no" and score_before_benefits >= 30:
        score += 10; reasons.append("Not receiving any government benefits")
        needs.add("Check scheme eligibility")

    score = min(score, 100)
    level = "HIGH" if score >= 60 else "MEDIUM" if score >= 30 else "LOW"
    return {"score": score, "level": level,
            "reasons": reasons, "needs": sorted(needs)}
