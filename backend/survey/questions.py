"""Survey question definitions with Korean text and dimension mappings."""

QUESTIONS = [
    {
        "id": "travel_style",
        "question": "어떤 여행 스타일을 선호하시나요?",
        "subtitle": "복수 선택 가능",
        "type": "multi_choice",
        "options": [
            {"value": "relaxation", "label": "휴양/릴렉스", "icon": "🏖️"},
            {"value": "adventure", "label": "모험/액티비티", "icon": "🏔️"},
            {"value": "culture", "label": "문화/역사 탐방", "icon": "🏛️"},
            {"value": "food", "label": "맛집/미식 탐험", "icon": "🍜"},
            {"value": "shopping", "label": "쇼핑", "icon": "🛍️"},
            {"value": "nightlife", "label": "나이트라이프", "icon": "🌃"},
            {"value": "nature", "label": "자연/에코투어", "icon": "🌿"},
        ],
        "min_select": 1,
        "max_select": 4,
    },
    {
        "id": "budget",
        "question": "1일 예상 예산은 어느 정도인가요?",
        "subtitle": "항공 제외",
        "type": "single_choice",
        "options": [
            {"value": "budget", "label": "10만원 이하", "icon": "💰", "description": "저예산 여행"},
            {"value": "moderate", "label": "10~25만원", "icon": "💰💰", "description": "보통"},
            {"value": "comfortable", "label": "25~50만원", "icon": "💰💰💰", "description": "여유로운 여행"},
            {"value": "luxury", "label": "50만원 이상", "icon": "💰💰💰💰", "description": "럭셔리"},
        ],
    },
    {
        "id": "climate",
        "question": "선호하는 날씨/기후는?",
        "type": "single_choice",
        "options": [
            {"value": "warm_dry", "label": "따뜻하고 건조한", "icon": "☀️"},
            {"value": "tropical", "label": "덥고 습한 (열대)", "icon": "🌴"},
            {"value": "temperate", "label": "선선한/온대", "icon": "🍂"},
            {"value": "cold", "label": "추운/겨울 스포츠", "icon": "❄️"},
            {"value": "any", "label": "상관없음", "icon": "🤷"},
        ],
    },
    {
        "id": "duration",
        "question": "여행 기간은 얼마나 되나요?",
        "type": "single_choice",
        "options": [
            {"value": "weekend", "label": "2~3일 (주말여행)", "icon": "🗓️"},
            {"value": "short", "label": "4~5일 (짧은 휴가)", "icon": "🗓️"},
            {"value": "week", "label": "6~9일 (일주일 내외)", "icon": "🗓️"},
            {"value": "long", "label": "10일 이상 (장기여행)", "icon": "🗓️"},
        ],
    },
    {
        "id": "companions",
        "question": "누구와 함께 여행하시나요?",
        "type": "single_choice",
        "options": [
            {"value": "solo", "label": "혼자", "icon": "🙋"},
            {"value": "couple", "label": "연인/배우자", "icon": "👫"},
            {"value": "family", "label": "가족", "icon": "👨‍👩‍👧‍👦"},
            {"value": "friends", "label": "친구들", "icon": "👯"},
        ],
    },
    {
        "id": "travel_month",
        "question": "언제 출발 예정인가요?",
        "type": "single_choice",
        "options": [
            {"value": "spring", "label": "봄 (3~5월)", "icon": "🌸"},
            {"value": "summer", "label": "여름 (6~8월)", "icon": "☀️"},
            {"value": "fall", "label": "가을 (9~11월)", "icon": "🍁"},
            {"value": "winter", "label": "겨울 (12~2월)", "icon": "❄️"},
            {"value": "undecided", "label": "미정", "icon": "📅"},
        ],
    },
    {
        "id": "departure",
        "question": "출발 도시는 어디인가요?",
        "type": "single_choice",
        "options": [
            {"value": "ICN", "label": "서울/인천", "icon": "✈️"},
            {"value": "PUS", "label": "부산/김해", "icon": "✈️"},
            {"value": "CJU", "label": "제주", "icon": "✈️"},
            {"value": "other", "label": "기타", "icon": "✈️"},
        ],
    },
    {
        "id": "priorities",
        "question": "다음 항목의 중요도를 매겨주세요",
        "subtitle": "1(낮음) ~ 5(높음)",
        "type": "slider_group",
        "items": [
            {"key": "value", "label": "가성비", "icon": "💵", "min": 1, "max": 5, "default": 3},
            {"key": "safety", "label": "안전", "icon": "🛡️", "min": 1, "max": 5, "default": 3},
            {"key": "food_quality", "label": "음식", "icon": "🍽️", "min": 1, "max": 5, "default": 3},
            {"key": "sightseeing", "label": "볼거리", "icon": "👀", "min": 1, "max": 5, "default": 3},
            {"key": "accessibility", "label": "이동 편의성", "icon": "🚇", "min": 1, "max": 5, "default": 3},
        ],
    },
]


# Season to months mapping
SEASON_MONTHS = {
    "spring": [3, 4, 5],
    "summer": [6, 7, 8],
    "fall": [9, 10, 11],
    "winter": [12, 1, 2],
    "undecided": list(range(1, 13)),
}

# Climate mapping: user preference -> compatible destination climate types
CLIMATE_COMPAT = {
    "warm_dry": {"arid": 1.0, "temperate": 0.6, "tropical": 0.4, "cold": 0.1},
    "tropical": {"tropical": 1.0, "arid": 0.4, "temperate": 0.3, "cold": 0.0},
    "temperate": {"temperate": 1.0, "arid": 0.5, "cold": 0.4, "tropical": 0.3},
    "cold": {"cold": 1.0, "temperate": 0.5, "arid": 0.1, "tropical": 0.0},
    "any": {"tropical": 0.8, "temperate": 0.8, "arid": 0.8, "cold": 0.8},
}
