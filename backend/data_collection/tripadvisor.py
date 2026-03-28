from backend.data_collection.collector import ApifyCollector

ACTOR_ID = "maxcopell/tripadvisor"


# Destinations defined by COUNTRY (or territory)
DESTINATIONS = {
    # East Asia
    "japan": {
        "query": "Japan",
        "name_ko": "일본",
        "region": "East Asia",
        "major_cities": ["도쿄", "오사카", "교토", "후쿠오카"],
    },
    "taiwan": {
        "query": "Taiwan",
        "name_ko": "대만",
        "region": "East Asia",
        "major_cities": ["타이베이", "가오슝", "지우펀"],
    },
    "hong_kong": {
        "query": "Hong Kong",
        "name_ko": "홍콩",
        "region": "East Asia",
        "major_cities": ["홍콩 섬", "구룡", "란타우"],
    },
    # Southeast Asia
    "thailand": {
        "query": "Thailand",
        "name_ko": "태국",
        "region": "Southeast Asia",
        "major_cities": ["방콕", "치앙마이", "푸켓", "파타야"],
    },
    "vietnam": {
        "query": "Vietnam",
        "name_ko": "베트남",
        "region": "Southeast Asia",
        "major_cities": ["다낭", "하노이", "호치민", "나트랑"],
    },
    "singapore": {
        "query": "Singapore",
        "name_ko": "싱가포르",
        "region": "Southeast Asia",
        "major_cities": ["싱가포르"],
    },
    "indonesia": {
        "query": "Indonesia",
        "name_ko": "인도네시아",
        "region": "Southeast Asia",
        "major_cities": ["발리", "자카르타", "롬복"],
    },
    "philippines": {
        "query": "Philippines",
        "name_ko": "필리핀",
        "region": "Southeast Asia",
        "major_cities": ["세부", "보라카이", "마닐라", "팔라완"],
    },
    "malaysia": {
        "query": "Malaysia",
        "name_ko": "말레이시아",
        "region": "Southeast Asia",
        "major_cities": ["쿠알라룸푸르", "랑카위", "코타키나발루"],
    },
    # Europe
    "france": {
        "query": "France",
        "name_ko": "프랑스",
        "region": "Europe",
        "major_cities": ["파리", "니스", "리옹"],
    },
    "uk": {
        "query": "United Kingdom",
        "name_ko": "영국",
        "region": "Europe",
        "major_cities": ["런던", "에든버러", "맨체스터"],
    },
    "spain": {
        "query": "Spain",
        "name_ko": "스페인",
        "region": "Europe",
        "major_cities": ["바르셀로나", "마드리드", "세비야"],
    },
    "italy": {
        "query": "Italy",
        "name_ko": "이탈리아",
        "region": "Europe",
        "major_cities": ["로마", "피렌체", "베네치아", "밀라노"],
    },
    "czech": {
        "query": "Czech Republic",
        "name_ko": "체코",
        "region": "Europe",
        "major_cities": ["프라하", "체스키크룸로프"],
    },
    "switzerland": {
        "query": "Switzerland",
        "name_ko": "스위스",
        "region": "Europe",
        "major_cities": ["취리히", "루체른", "인터라켄"],
    },
    # Americas
    "usa": {
        "query": "United States",
        "name_ko": "미국",
        "region": "North America",
        "major_cities": ["뉴욕", "LA", "호놀룰루", "샌프란시스코"],
    },
    # Oceania & Pacific
    "australia": {
        "query": "Australia",
        "name_ko": "호주",
        "region": "Oceania",
        "major_cities": ["시드니", "멜버른", "골드코스트"],
    },
    "guam": {
        "query": "Guam",
        "name_ko": "괌",
        "region": "Pacific",
        "major_cities": ["투몬", "하갓냐"],
    },
    "saipan": {
        "query": "Saipan",
        "name_ko": "사이판",
        "region": "Pacific",
        "major_cities": ["가라판", "마나가하"],
    },
}


def collect_destination(destination_key: str, collector: ApifyCollector | None = None):
    """Collect data for a single country/destination."""
    if destination_key not in DESTINATIONS:
        raise ValueError(f"Unknown destination: {destination_key}")

    dest = DESTINATIONS[destination_key]
    collector = collector or ApifyCollector()

    # Collect hotels
    hotels = collector.run_actor(ACTOR_ID, {
        "query": dest["query"],
        "maxItems": 20,
        "language": "en",
        "currency": "USD",
        "includeHotels": True,
        "includeRestaurants": False,
        "includeAttractions": False,
    })
    collector.save_raw(hotels, f"{destination_key}_hotels.json")

    # Collect restaurants
    restaurants = collector.run_actor(ACTOR_ID, {
        "query": dest["query"],
        "maxItems": 20,
        "language": "en",
        "currency": "USD",
        "includeHotels": False,
        "includeRestaurants": True,
        "includeAttractions": False,
    })
    collector.save_raw(restaurants, f"{destination_key}_restaurants.json")

    # Collect attractions via Google Places (TripAdvisor attractions blocked)
    from backend.data_collection.google_places import collect_places
    from backend.etl.transformers import DESTINATION_META
    meta = DESTINATION_META.get(destination_key, {})
    attractions = collect_places(
        query=f"tourist attractions in {dest['query']}",
        destination_key=destination_key,
        max_items=30,
        collector=collector,
        lat=meta.get("lat"),
        lng=meta.get("lng"),
    )

    return {
        "hotels": len(hotels),
        "restaurants": len(restaurants),
        "attractions": len(attractions),
    }


def collect_all(keys: list[str] | None = None, collector: ApifyCollector | None = None):
    """Collect data for multiple destinations."""
    keys = keys or list(DESTINATIONS.keys())
    collector = collector or ApifyCollector()
    results = {}
    for key in keys:
        print(f"Collecting: {key}...")
        try:
            results[key] = collect_destination(key, collector)
            print(f"  Done: {results[key]}")
        except Exception as e:
            print(f"  Error: {e}")
            results[key] = {"error": str(e)}
    return results
