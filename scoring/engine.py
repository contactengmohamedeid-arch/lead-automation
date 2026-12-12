# I used 100 points scale 
"""
Signal	                            Points
Clear need matching the service 	+25
Budget is provided	                +20
Timeline is within one month	    +20
Customer is a decision-maker	    +20
Company is identified	            +10
Contact information is available	+5
Maximum	                            100
=====================================================
Classification:
Score	Category
70-100	Hot
40-69	Warm
0-39	Cold
=====================================================
Hot: Strong buying intent, realistic budget, and a clear timeline.
Warm: Genuine interest, but some important qualification information is missing.
Cold: Weak buying intent or no meaningful indication that the person is ready to buy.
"""


from schemas.lead import (
    QualificationData,
    ContactInfo,
    ScoringResult,
    LeadScore,
)


def is_near_term(timeline: str | None) -> bool:
    """
    Check whether the customer wants to start soon.

    This is a simple MVP keyword-based check.
    """

    if not timeline:
        return False

    normalized = timeline.lower().strip()

    near_term_phrases = [
        "asap",
        "immediately",
        "right away",
        "this week",
        "next week",
        "within a week",
        "within two weeks",
        "within 2 weeks",
        "within 30 days",
        "within a month",
        "this month",
        "next month",
    ]

    return any(
        phrase in normalized
        for phrase in near_term_phrases
    )


def score_lead( qualification: QualificationData , contact: ContactInfo) -> ScoringResult:
    """
    Calculate a lead score using a deterministic scoring rubric.

    Returns a ScoringResult containing:
    - Category: Hot, Warm, or Cold
    - Explanation
    - Confidence
    - Scoring signals
    """

    points = 0
    signals = []
    known_fields = 0

    # 1. Clear customer need: 25 points
    if qualification.need:
        points += 25
        known_fields += 1
        signals.append("Clear customer need: +25")
    else:
        signals.append("Customer need is unknown: +0")

    # 2. Budget provided: 20 points
    if qualification.budget is not None:
        known_fields += 1

        if qualification.budget > 0:
            points += 20
            signals.append("Budget provided: +20")
        else:
            signals.append("Budget is zero: +0")
    else:
        signals.append("Budget is unknown: +0")

    # 3. Near-term timeline: 20 points
    if qualification.timeline:
        known_fields += 1

        if is_near_term(qualification.timeline):
            points += 20
            signals.append("Near-term timeline: +20")
        else:
            signals.append("Timeline is not near-term: +0")
    else:
        signals.append("Timeline is unknown: +0")

    # 4. Decision-maker: 20 points
    if qualification.is_decision_maker is not None:
        known_fields += 1

        if qualification.is_decision_maker:
            points += 20
            signals.append("Decision-maker confirmed: +20")
        else:
            signals.append("Not the decision-maker: +0")
    else:
        signals.append("Decision-maker status unknown: +0")

    # 5. Company identified: 10 points
    if qualification.company:
        points += 10
        known_fields += 1
        signals.append("Company identified: +10")
    else:
        signals.append("Company unknown: +0")

    # 6. Contact information available: 5 points
    if contact.email or contact.phone:
        points += 5
        known_fields += 1
        signals.append("Contact information available: +5")
    else:
        signals.append("Contact information missing: +0")

    # Determine the lead category.
    if points >= 70:
        category = LeadScore.HOT
    elif points >= 40:
        category = LeadScore.WARM
    else:
        category = LeadScore.COLD
    
    confidence = known_fields / 6   # Confidence represents how much of the qualification 

    reason = (
        f"Lead received {points}/100 points. "
        f"Classification: {category.value}. "
        f"{known_fields}/6 qualification signals were available."
    )

    return ScoringResult(
        score=category,
        reason=reason,
        confidence=confidence,
        signals=signals,
    )
