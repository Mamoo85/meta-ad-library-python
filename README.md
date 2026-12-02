# Meta Ad Library search in Python

Search the Facebook and Instagram Ad Library by keyword or advertiser Page from Python, export every ad to CSV, and see at a glance who advertises most and which ads have run the longest.

```
$ python search_ads.py "meal kit" --max 40
40 ads -> meta_ads.csv

Advertisers with the most ads:
     7  Kroger
     5  HelloFresh
     5  eMeals
     3  The Wellness Journal
     2  Factor_
     ...

Longest-running ads (long runs usually mean the ad is working):
  1035 days  Salsarita's Fresh Mexican Grill: Taco night just got more fun! Enjoy a take-home Fiesta Pack ...
   628 days  Mason Genie: Here's the quickest, easiest way to keep your food fresher for longer!
   456 days  Made by Nacho: Every meal from Made by Nacho is a culinary experience designed by ...
```
(Real output from a run on 2 December 2026, US, active ads.)

> **Disclosure:** I build and maintain the Apify actor this script calls, [Meta Ad Library Scraper](https://apify.com/transparent_meteorite/meta-ad-library?fpr=rnmakg). It is a paid, pay-per-result actor, and links to Apify in this README carry my referral code. The script itself is MIT licensed.

## Why not the official Ad Library API?

Meta's official [Ad Library API](https://www.facebook.com/ads/library/api) needs a verified developer identity and returns ads about social issues, elections or politics. Ordinary commercial ads are available through it only for ads delivered in the EU. The public [Ad Library website](https://www.facebook.com/ads/library/) shows every active ad in every country, but it has no export. The actor reads the same public library and returns structured rows: advertiser, ad text, link, call to action, start date, days running, platforms, and image and video URLs.

Typical uses: competitor research, creative swipe files, checking whether a brand is advertising right now, monitoring new ads in a niche, and agency prospecting (brands that run ads have a marketing budget).

## Quick start

1. Create a free Apify account ([apify.com](https://apify.com/?fpr=rnmakg)). The free plan includes monthly platform credit.
2. Copy your API token from **Console > Settings > API & Integrations**.
3. Run:

```bash
git clone https://github.com/Mamoo85/meta-ad-library-python
cd meta-ad-library-python
pip install -r requirements.txt
export APIFY_TOKEN=your_token          # PowerShell: $env:APIFY_TOKEN="your_token"
python search_ads.py "meal kit"
```

## Options

| Flag | Meaning | Default |
|---|---|---|
| `terms` | One or more keywords or advertiser names | |
| `--page-ids` | Numeric Page ids, for every ad one Page runs (the `view_all_page_id` in an Ad Library URL) | |
| `--country` | Two-letter country code, or `ALL` | `US` |
| `--status` | `active`, `inactive` or `all` | `active` |
| `--media` | `all`, `image`, `video`, `meme`, `none` | `all` |
| `--max` | Total ads to return (you pay per ad) | `100` |
| `--new-only` | Skip ads an earlier run already returned (for daily monitoring) | off |
| `--csv` | Output path | `meta_ads.csv` |

## Output columns

`pageName, pageId, startDate, daysRunning, isActive, platforms, mediaType, bodyText, title, linkUrl, ctaText, variationsCount, imageUrls, videoUrls, libraryUrl`

List fields (platforms, image and video URLs) are joined with ` | `. The actor returns more fields, including the Page's like count and categories; add them to `CSV_FIELDS` if you need them.

## Watching competitors

Run it on a schedule with `--new-only` and a fixed list of Page ids, and each run returns only ads the Pages launched since the previous run. Any scheduler works (cron, GitHub Actions, or an Apify schedule on the actor itself).

## Cost

$0.00057 per ad on the Apify free plan plus a $0.00005 start fee per run, so 1,000 ads is under $0.60. `--max` caps each run.

## Related

- [Meta Ad Library Scraper on Apify](https://apify.com/transparent_meteorite/meta-ad-library?fpr=rnmakg)
- [Competitor Ads Checker by Domain](https://apify.com/transparent_meteorite/ad-footprint-by-domain?fpr=rnmakg): give it a list of company domains and it reports whether each one is advertising on Google and Meta, with sample ads.
- Tutorial: [Search the Meta Ad Library from Python](https://mamoo85.github.io/open-data-actors/articles/search-meta-ad-library-python.html)

Questions or a field you need? Open an issue here.
