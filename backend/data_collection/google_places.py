from backend.data_collection.collector import ApifyCollector

ACTOR_ID = "compass/crawler-google-places"


def collect_places(query: str, destination_key: str, max_items: int = 30,
                   collector: ApifyCollector | None = None,
                   lat: float | None = None, lng: float | None = None):
    """Collect Google Places data for a destination.

    Uses coordinates (as a GeoJSON point) to center the search on the correct location.
    """
    collector = collector or ApifyCollector()

    run_input = {
        "searchStringsArray": [query],
        "maxCrawledPlacesPerSearch": max_items,
        "language": "en",
    }

    # Use GeoJSON Point for geolocation
    if lat is not None and lng is not None:
        run_input["customGeolocation"] = {
            "type": "Point",
            "coordinates": [lng, lat],  # GeoJSON is [longitude, latitude]
        }

    items = collector.run_actor(ACTOR_ID, run_input)
    collector.save_raw(items, f"{destination_key}_google_places.json")
    return items
