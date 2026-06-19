import logging
import re
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from sqlmodel import Session, select

from app.database import engine          # adjust import to match your actual engine location
from app.models.movie import Movie

BASE_URL = "https://mydramalist.com"
LIST_URL = f"{BASE_URL}/movies/popular"     # confirm this is the actual listing path you're targeting
MAX_PAGES = 5                              # how many listing pages to walk per run
REQUEST_DELAY = 1.0                        # seconds between every request — be polite

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; HiringTaskScraper/1.0)"
}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def fetch(url: str) -> BeautifulSoup:
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    time.sleep(REQUEST_DELAY)
    return BeautifulSoup(resp.text, "html.parser")


def parse_listing_page(soup: BeautifulSoup) -> list[dict]:
    """One <div class="box" id="mdl-XXXX"> per title on the listing page."""
    items = []
    for box in soup.select("div.box[id^='mdl-']"):
        mdl_id = box["id"].replace("mdl-", "")

        title_anchor = box.select_one("h6.title a:not(.btn-manage-list)")
        if not title_anchor:
            continue
        title = title_anchor.get_text(strip=True)
        source_url = urljoin(BASE_URL, title_anchor["href"])

        meta_span = box.select_one("span.text-muted")          # e.g. "Korean Movie - 2016"
        year = None
        if meta_span:
            match = re.search(r"\d{4}", meta_span.get_text())
            if match:
                year = int(match.group())

        img = box.select_one("div.film-cover img")
        thumbnail_url = img.get("data-src") or img.get("src") if img else None

        items.append({
            "mdl_id": mdl_id,
            "title": title,
            "source_url": source_url,
            "release_year": year,
            "thumbnail_url": thumbnail_url,
        })
    return items


def parse_genres(detail_soup: BeautifulSoup) -> list[str]:
    """Genres only live on the detail page, inside <li class="show-genres">."""
    genre_li = detail_soup.select_one("li.show-genres")
    if not genre_li:
        return []
    return [a.get_text(strip=True) for a in genre_li.select("a.text-primary")]


def scrape() -> None:
    with Session(engine) as session:
        existing_urls = set(session.exec(select(Movie.source_url)).all())
        new_count = 0

        for page in range(1, MAX_PAGES + 1):
            page_url = f"{LIST_URL}?page={page}"
            logger.info(f"Fetching listing page {page}: {page_url}")
            soup = fetch(page_url)
            items = parse_listing_page(soup)

            if not items:
                logger.info("No more items found — stopping pagination.")
                break

            for item in items:
                if item["source_url"] in existing_urls:
                    logger.info(f"Skipping duplicate: {item['title']}")
                    continue

                logger.info(f"Fetching detail page for genres: {item['title']}")
                try:
                    detail_soup = fetch(item["source_url"])
                    item["genres"] = parse_genres(detail_soup)
                except requests.RequestException as e:
                    logger.warning(f"Detail page failed for {item['title']}: {e}")
                    item["genres"] = []

                session.add(Movie(**item))
                existing_urls.add(item["source_url"])
                new_count += 1

            session.commit()

        logger.info(f"Done. Inserted {new_count} new movies.")


if __name__ == "__main__":
    scrape()