"""Core soil intelligence logic for the AI Digital Soil Health Card Generator.

This module is intentionally local and rule-based for now.
It includes clear extension points for future ML and database layers.
"""

from typing import Dict, List, Tuple


def score_parameter(
    value: float,
    low: float,
    optimal_low: float,
    optimal_high: float,
    high: float,
) -> int:
    """Score one soil parameter using dynamic bounds.

    Returns:
        10: value within optimal range
         6: value outside optimal but still inside safe bounds
         2: severe deficiency/excess (outside safe bounds)
    """
    if not (low <= optimal_low <= optimal_high <= high):
        raise ValueError("Invalid range configuration for score_parameter.")

    if optimal_low <= value <= optimal_high:
        return 10
    if low <= value <= high:
        return 6
    return 2


def calculate_soil_health(
    n: float,
    p: float,
    k: float,
    ph: float,
    oc: float,
) -> Tuple[float, str]:
    """Calculate soil health score percentage and health category."""
    parameter_scores = [
        score_parameter(n, 140, 280, 560, 700),
        score_parameter(p, 5, 10, 25, 40),
        score_parameter(k, 55, 110, 280, 350),
        score_parameter(ph, 5.5, 6.0, 7.5, 8.5),
        score_parameter(oc, 0.3, 0.5, 0.75, 1.2),
    ]

    total_score = sum(parameter_scores)  # out of 50
    percentage_score = round((total_score / 50) * 100, 2)

    if percentage_score >= 80:
        health_status = "Excellent"
    elif percentage_score >= 60:
        health_status = "Good"
    elif percentage_score >= 40:
        health_status = "Moderate"
    else:
        health_status = "Poor"

    return percentage_score, health_status


def detect_deficiencies(n: float, p: float, k: float, ph: float, oc: float) -> List[str]:
    """Detect nutrient and soil condition deficiencies."""
    issues: List[str] = []

    if n < 280:
        issues.append("Nitrogen deficiency")
    if p < 10:
        issues.append("Phosphorus deficiency")
    if k < 110:
        issues.append("Potassium deficiency")

    if ph < 6.0:
        issues.append("Soil is acidic")
    elif ph > 7.5:
        issues.append("Soil is alkaline")

    if oc < 0.5:
        issues.append("Low organic carbon")

    return issues


def improvement_suggestions(issues: List[str]) -> List[str]:
    """Map known soil issues to practical corrective actions."""
    suggestion_map: Dict[str, str] = {
        "Nitrogen deficiency": "Apply urea or compost manure",
        "Phosphorus deficiency": "Use SSP/DAP and incorporate rock phosphate",
        "Potassium deficiency": "Apply MOP (Muriate of Potash) or wood ash",
        "Soil is acidic": "Apply agricultural lime and add organic matter",
        "Soil is alkaline": "Use gypsum and sulfur-based amendments",
        "Low organic carbon": "Add FYM, green manure, and crop residue",
    }

    suggestions: List[str] = []
    for issue in issues:
        recommendation = suggestion_map.get(issue)
        if recommendation and recommendation not in suggestions:
            suggestions.append(recommendation)
    return suggestions


def recommend_crops(n: float, p: float, k: float, ph: float) -> List[str]:
    """Provide rule-based crop recommendations and return unique crop names."""
    crops: List[str] = []

    # Wheat, Rice → optimal nitrogen + neutral pH
    if 280 <= n <= 560 and 6.0 <= ph <= 7.5:
        crops.extend(["Wheat", "Rice"])

    # Potato → acidic soil
    if ph < 6.0:
        crops.append("Potato")

    # Pulses → low nitrogen
    if n < 280:
        crops.append("Pulses")

    # Sugarcane → high potassium
    if k > 280:
        crops.append("Sugarcane")

    # Use phosphorus as a tie-breaker for rice suitability when N/pH are close.
    if 8 <= p <= 30 and 240 <= n <= 600 and 5.8 <= ph <= 7.8:
        crops.append("Rice")

    return list(dict.fromkeys(crops))