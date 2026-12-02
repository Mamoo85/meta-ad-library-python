"""Search the Meta (Facebook + Instagram) Ad Library from Python and export ads to CSV.

Usage
-----
    export APIFY_TOKEN=...            # Windows PowerShell: $env:APIFY_TOKEN="..."
    python search_ads.py "meal kit"
    python search_ads.py "running shoes" "trail shoes" --country GB --max 200
    python search_ads.py --page-ids 15087023444 --status all --csv nike_ads.csv

Prints the advertisers with the most ads and the longest-running ads, and writes
every ad (text, link, start date, platforms, media URLs) to a CSV.
"""
import argparse
import csv
import os
import sys
from collections import Counter

from apify_client import ApifyClient

ACTOR_ID = "transparent_meteorite/meta-ad-library"
CSV_FIELDS = [
    "pageName", "pageId", "startDate", "daysRunning", "isActive", "platforms",
    "mediaType", "bodyText", "title", "linkUrl", "ctaText", "variationsCount",
    "imageUrls", "videoUrls", "libraryUrl",
]


def run_actor(token: str, run_input: dict) -> list[dict]:
    """Start the actor, wait for it to finish, return the dataset rows.

    Works with apify-client 1.x/2.x (call() returns a dict) and 3.x (returns a model).
    """
    client = ApifyClient(token)
    run = client.actor(ACTOR_ID).call(run_input=run_input)
    if run is None:
        sys.exit("The actor run did not start.")
    if isinstance(run, dict):
        status, dataset_id = run.get("status"), run.get("defaultDatasetId")
    else:
        status, dataset_id = run.status, run.default_dataset_id
    status = str(getattr(status, "value", status))
    if status != "SUCCEEDED":
        sys.exit(f"The actor run ended with status {status}.")
    return list(client.dataset(dataset_id).iterate_items())


def flat(value):
    """Lists become 'a | b' so they fit in one CSV cell."""
    if isinstance(value, list):
        return " | ".join(str(v) for v in value)
    return value


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("terms", nargs="*", help="keywords or advertiser names")
    p.add_argument("--page-ids", nargs="*", default=[], help="numeric Facebook Page ids (view_all_page_id in an Ad Library URL)")
    p.add_argument("--country", default="US", help="two-letter country code, or ALL")
    p.add_argument("--status", default="active", choices=["active", "inactive", "all"])
    p.add_argument("--media", default="all", help="all, image, video, meme or none")
    p.add_argument("--max", type=int, default=100, help="total ads to return (you pay per ad)")
    p.add_argument("--new-only", action="store_true", help="skip ads an earlier run already returned")
    p.add_argument("--csv", default="meta_ads.csv")
    a = p.parse_args()

    token = os.getenv("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first (Apify console > Settings > API & Integrations).")
    if not a.terms and not a.page_ids:
        sys.exit("Give at least one search term or --page-ids.")

    run_input = {
        "country": a.country,
        "activeStatus": a.status,
        "mediaType": a.media,
        "maxItems": a.max,
        "onlyNewSinceLastRun": a.new_only,
    }
    if a.terms:
        run_input["searchTerms"] = a.terms
    if a.page_ids:
        run_input["pageIds"] = a.page_ids

    ads = run_actor(token, run_input)

    with open(a.csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        for ad in ads:
            w.writerow({k: flat(ad.get(k)) for k in CSV_FIELDS})
    print(f"{len(ads)} ads -> {a.csv}\n")

    print("Advertisers with the most ads:")
    for name, n in Counter(ad.get("pageName") for ad in ads).most_common(10):
        print(f"  {n:4}  {name}")

    print("\nLongest-running ads (long runs usually mean the ad is working):")
    longest = sorted(ads, key=lambda ad: ad.get("daysRunning") or 0, reverse=True)[:5]
    for ad in longest:
        text = " ".join(str(ad.get("bodyText") or "").split())[:70]
        print(f"  {str(ad.get('daysRunning')).rjust(4)} days  {ad.get('pageName')}: {text}")


if __name__ == "__main__":
    main()
