"""Place labels for browsing monitors.

A place label is only a way to group stations that already have measurements.
It does not create a reading for a town that has no monitor.

Assignment order:
1. If a listed place name appears in the station name, use that place.
2. Otherwise use the nearest listed place within 20 km of the station coordinate.
3. Otherwise keep the station name as the place label.
"""

from __future__ import annotations

import math
import re

# Approximate town centres used only for grouping. Coordinates are WGS84.
# These are not air-quality measurements.
PLACES: list[tuple[str, float, float]] = [
    ("Abbottabad", 34.1688, 73.2215),
    ("Attock", 33.7667, 72.3598),
    ("Badin", 24.6550, 68.8370),
    ("Bahawalnagar", 29.9987, 73.2536),
    ("Bahawalpur", 29.3956, 71.6836),
    ("Bannu", 32.9889, 70.6056),
    ("Batkhela", 34.6178, 71.9714),
    ("Bhakkar", 31.6269, 71.0657),
    ("Bhalwal", 32.2653, 72.8981),
    ("Burewala", 30.1667, 72.6500),
    ("Chakwal", 32.9328, 72.8630),
    ("Charsadda", 34.1453, 71.7308),
    ("Chichawatni", 30.5300, 72.6911),
    ("Chiniot", 31.7200, 72.9789),
    ("Chishtian", 29.7972, 72.8578),
    ("Dadu", 26.7319, 67.7750),
    ("Daska", 32.3242, 74.3500),
    ("Dera Ghazi Khan", 30.0561, 70.6348),
    ("Dera Ismail Khan", 31.8314, 70.9017),
    ("Faisalabad", 31.4504, 73.1350),
    ("Ghotki", 28.0044, 69.3157),
    ("Gilgit", 35.9208, 74.3083),
    ("Gojra", 31.1492, 72.6833),
    ("Gujranwala", 32.1877, 74.1945),
    ("Gujrat", 32.5739, 74.0789),
    ("Gwadar", 25.1264, 62.3225),
    ("Hafizabad", 32.0712, 73.6880),
    ("Haripur", 33.9944, 72.9331),
    ("Hasilpur", 29.6922, 72.5458),
    ("Hyderabad", 25.3960, 68.3578),
    ("Islamabad", 33.6844, 73.0479),
    ("Jacobabad", 28.2769, 68.4514),
    ("Jaranwala", 31.3333, 73.4181),
    ("Jhang", 31.2781, 72.3317),
    ("Jhelum", 32.9425, 73.7257),
    ("Kamalia", 30.7271, 72.6461),
    ("Kamber", 27.5868, 68.0007),
    ("Karachi", 24.8607, 67.0011),
    ("Kasur", 31.1156, 74.4467),
    ("Khairpur", 27.5295, 68.7592),
    ("Khanewal", 30.3017, 71.9321),
    ("Khanpur", 28.6471, 70.6620),
    ("Khushab", 32.2967, 72.3525),
    ("Khuzdar", 27.8000, 66.6167),
    ("Kohat", 33.5869, 71.4414),
    ("Kot Addu", 30.4692, 70.9669),
    ("Kotri", 25.3656, 68.3083),
    ("Lahore", 31.5204, 74.3587),
    ("Larkana", 27.5590, 68.2120),
    ("Layyah", 30.9613, 70.9390),
    ("Lodhran", 29.5339, 71.6324),
    ("Loralai", 30.7581, 68.6619),
    ("Chakbeli Khan", 33.2361, 72.9137),
    ("Mandi Bahauddin", 32.5870, 73.4917),
    ("Mansehra", 34.3300, 73.2000),
    ("Mardan", 34.1986, 72.0404),
    ("Mianwali", 32.5853, 71.5436),
    ("Mingora", 34.7717, 72.3600),
    ("Mirpur", 33.1478, 73.7519),
    ("Mirpur Khas", 25.5276, 69.0126),
    ("Multan", 30.1575, 71.5249),
    ("Muridke", 31.8020, 74.2572),
    ("Muzaffarabad", 34.3700, 73.4711),
    ("Muzaffargarh", 30.0703, 71.1933),
    ("Narowal", 32.1020, 74.8730),
    ("Nawabshah", 26.2442, 68.4100),
    ("Nowshera", 34.0153, 71.9747),
    ("Okara", 30.8081, 73.4458),
    ("Pakpattan", 30.3431, 73.3894),
    ("Peshawar", 34.0151, 71.5249),
    ("Quetta", 30.1798, 66.9750),
    ("Rahim Yar Khan", 28.4202, 70.2952),
    ("Rawalpindi", 33.5651, 73.0169),
    ("Sadiqabad", 28.3062, 70.1307),
    ("Sahiwal", 30.6682, 73.1114),
    ("Sargodha", 32.0836, 72.6711),
    ("Sheikhupura", 31.7131, 73.9783),
    ("Shikarpur", 27.9556, 68.6382),
    ("Sialkot", 32.4945, 74.5229),
    ("Sibi", 29.5430, 67.8773),
    ("Sukkur", 27.7052, 68.8574),
    ("Swabi", 34.1202, 72.4700),
    ("Taxila", 33.7463, 72.8397),
    ("Toba Tek Singh", 30.9709, 72.4827),
    ("Turbat", 26.0031, 63.0544),
    ("Vehari", 30.0419, 72.3528),
    ("Wah", 33.7715, 72.7511),
    ("Wazirabad", 32.4432, 74.1200),
    ("Zhob", 31.3417, 69.4486),
    ("Arifwala", 30.2906, 73.0657),
    ("Baffa", 34.4375, 73.2231),
    ("Jauharabad", 32.2902, 72.2818),
    ("Kharian", 32.8110, 73.8650),
    ("Raiwind", 31.2480, 74.2153),
    ("Rawalakot", 33.8578, 73.7604),
    ("Rojhan", 28.6873, 69.9536),
    ("Pindi Bhattian", 31.8984, 73.2734),
    ("Kamoke", 31.9753, 74.2231),
    ("Murree", 33.9070, 73.3943),
    ("Skardu", 35.2971, 75.6333),
    ("Chitral", 35.8518, 71.7864),
    ("Hub", 25.0670, 66.9170),
    ("Thatta", 24.7475, 67.9239),
    ("Umerkot", 25.3614, 69.7361),
    ("Shahdadkot", 27.8473, 67.9068),
    ("Kandhkot", 28.2457, 69.1797),
    ("Kashmore", 28.4326, 69.5836),
    ("Jampur", 29.6422, 70.5953),
    ("Taunsa", 30.7036, 70.6505),
    ("Kabirwala", 30.4047, 71.8627),
    ("Mailsi", 29.8011, 72.1736),
    ("Dunyapur", 29.8028, 71.7433),
    ("Jalalpur Pirwala", 29.5050, 71.2220),
    ("Shujabad", 29.8800, 71.2933),
    ("Renala Khurd", 30.8800, 73.5900),
    ("Depalpur", 30.6708, 73.6531),
    ("Pattoki", 31.0200, 73.8500),
    ("Chunian", 30.9660, 73.9800),
    ("Kamoke", 31.9753, 74.2231),
    ("Sambrial", 32.4783, 74.3533),
    ("Daska", 32.3242, 74.3500),
    ("Pasrur", 32.2629, 74.6633),
    ("Shakargarh", 32.2636, 75.1600),
    ("Narowal", 32.1020, 74.8730),
    ("Kotli", 33.5184, 73.9022),
    ("Bagh", 33.9800, 73.7761),
    ("Bhimber", 32.9746, 74.0789),
    ("Hattian Bala", 34.1691, 73.7432),
    ("Gujar Khan", 33.2541, 73.3043),
    ("Kahuta", 33.5917, 73.3875),
    ("Murree", 33.9070, 73.3943),
    ("Hassan Abdal", 33.8195, 72.6890),
    ("Fateh Jang", 33.5649, 72.6428),
    ("Pindi Gheb", 33.2409, 72.2648),
    ("Talagang", 32.9277, 72.4159),
    ("Kallar Kahar", 32.7800, 72.7000),
    ("Choa Saidan Shah", 32.7194, 72.9861),
    ("Lalamusa", 32.7012, 73.9574),
    ("Kharian", 32.8110, 73.8650),
    ("Sarai Alamgir", 32.9047, 73.7552),
    ("Phalia", 32.4310, 73.5790),
    ("Malakwal", 32.5544, 73.2127),
    ("Bhalwal", 32.2653, 72.8981),
    ("Kot Momin", 32.1886, 73.0297),
    ("Shahpur", 32.2682, 72.4680),
    ("Sahiwal Sargodha", 31.9739, 72.3311),
    ("Bhera", 32.4821, 72.9086),
    ("Mianwali", 32.5853, 71.5436),
    ("Isa Khel", 32.6750, 71.2800),
    ("Piplan", 32.2850, 71.3610),
    ("Kalabagh", 32.9617, 71.5464),
    ("Darya Khan", 31.7847, 71.1019),
    ("Kallur Kot", 32.1550, 71.2660),
    ("Mankera", 31.3870, 71.4400),
    ("Dullewala", 31.8344, 71.4364),
    ("Mithi", 24.7370, 69.7970),
    ("Nankana Sahib", 31.4500, 73.7060),
    ("Zafarwal", 32.3446, 74.8999),
    ("Sehwan", 26.4244, 67.8613),
    ("Pirmahal", 30.7670, 72.4340),
    ("Jamshoro", 25.4300, 68.2800),
    ("Gadap", 25.0500, 67.1800),
    ("Malir", 24.8930, 67.2000),
    ("Kot Addu", 30.4692, 70.9669),
]


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * radius * math.asin(math.sqrt(a))


def assign_place(station_name: str, lat: float | None, lon: float | None) -> dict:
    name = station_name or ""
    normalised = f" {_norm(name)} "
    named_hits = []
    for place, plat, plon in PLACES:
        token = f" {_norm(place)} "
        if token not in normalised:
            continue
        distance = None
        if lat is not None and lon is not None:
            distance = haversine_km(lat, lon, plat, plon)
            # A name match is kept only when the monitor is near that place.
            # Otherwise a Karachi park named Bagh would be labelled as the town of Bagh.
            if distance > 35:
                continue
        named_hits.append((len(place), place, plat, plon, distance))
    if named_hits:
        named_hits.sort(reverse=True)
        _, place, plat, plon, distance = named_hits[0]
        return {
            "place": place,
            "place_method": "station name contains the place name",
            "place_distance_km": None if distance is None else round(distance, 1),
        }

    if lat is None or lon is None:
        return {
            "place": name or "Unnamed monitor",
            "place_method": "station name, coordinates missing",
            "place_distance_km": None,
        }

    nearest = min(PLACES, key=lambda item: haversine_km(lat, lon, item[1], item[2]))
    distance = haversine_km(lat, lon, nearest[1], nearest[2])
    if distance <= 30:
        return {
            "place": nearest[0],
            "place_method": "nearest listed place within 30 km",
            "place_distance_km": round(distance, 1),
        }
    return {
        "place": name or f"Monitor at {lat:.3f}, {lon:.3f}",
        "place_method": "station name, no listed place within 30 km",
        "place_distance_km": round(distance, 1),
    }
