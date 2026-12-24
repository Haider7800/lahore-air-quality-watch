"""US EPA 2024 PM2.5 AQI categories for 24-hour averages.

Breakpoints are from the EPA fact sheet published with the February 2024
PM NAAQS update, effective 6 May 2024:
https://www.epa.gov/system/files/documents/2024-02/pm-naaqs-air-quality-index-fact-sheet.pdf

These bands apply to a 24-hour average. They are not an official Pakistani
advisory, and they are not applied to a single hourly reading.
"""

from __future__ import annotations

# (low inclusive, high inclusive, category, plain-language note)
EPA_PM25_24H_BANDS = [
    (0.0, 9.0, "Good", "Air quality is satisfactory for most people."),
    (9.1, 35.4, "Moderate", "Air quality is acceptable, though some unusually sensitive people may notice effects."),
    (35.5, 55.4, "Unhealthy for sensitive groups", "Children, older adults, and people with heart or lung disease may be affected."),
    (55.5, 125.4, "Unhealthy", "Everyone may begin to feel effects; sensitive groups may feel more serious effects."),
    (125.5, 225.4, "Very unhealthy", "Health alert: everyone may experience more serious health effects."),
    (225.5, 500.4, "Hazardous", "Health warning of emergency conditions. The whole population is more likely to be affected."),
]


def classify_daily_pm25(value: float | None) -> dict | None:
    if value is None:
        return None
    if value < 0:
        return None
    for low, high, category, note in EPA_PM25_24H_BANDS:
        if low <= value <= high:
            return {
                "category": category,
                "low": low,
                "high": high,
                "note": note,
                "value_ugm3": round(float(value), 2),
            }
    return {
        "category": "Hazardous",
        "low": 225.5,
        "high": None,
        "note": "Health warning of emergency conditions. The whole population is more likely to be affected.",
        "value_ugm3": round(float(value), 2),
        "above_listed_breakpoint": True,
    }
