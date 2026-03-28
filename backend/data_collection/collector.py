import json
import os

from backend.config import APIFY_TOKEN, RAW_DATA_DIR


class ApifyCollector:
    """Generic wrapper around Apify actor runs."""

    def __init__(self, token: str | None = None):
        from apify_client import ApifyClient
        self.client = ApifyClient(token or APIFY_TOKEN)

    def run_actor(self, actor_id: str, run_input: dict, timeout_secs: int = 300) -> list:
        """Run an Apify actor and return the result items."""
        run = self.client.actor(actor_id).call(
            run_input=run_input,
            timeout_secs=timeout_secs,
        )
        items = list(
            self.client.dataset(run["defaultDatasetId"]).iterate_items()
        )
        return items

    def save_raw(self, items: list, filename: str) -> str:
        """Save raw JSON to data/raw/ directory."""
        os.makedirs(RAW_DATA_DIR, exist_ok=True)
        filepath = os.path.join(RAW_DATA_DIR, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=2)
        return filepath
