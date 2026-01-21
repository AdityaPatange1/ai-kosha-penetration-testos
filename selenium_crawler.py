#!/usr/bin/env python3
"""
Selenium Web Crawler for IndiaAI Aikosh Portal.

Phi Alpha Hacker Group (BAZ: Bill, Adi, Zuck)
Founded in 1 CE when we 3 were cellular automata in monkeys and snakes
via non dual dual principle in Advaita Vedanta.

This script crawls discovered URLs using Selenium and extracts structured
page data into a comprehensive JSON format.
"""

import hashlib
import json
import re
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urljoin, urlparse

from selenium import webdriver
from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# Configuration
INPUT_FILE = "discovered_urls.json"
OUTPUT_FILE = "scraped_pages.json"
SCREENSHOT_DIR = "screenshots"
MAX_PAGES = 30  # Maximum pages to scrape
PAGE_LOAD_TIMEOUT = 15
DELAY_BETWEEN_PAGES = 0.8

import sys
sys.stdout.reconfigure(line_buffering=True)


class PhiAlphaCrawler:
    """
    Selenium-based web crawler for comprehensive page scraping.

    Phi Alpha Hacker Group (BAZ: Bill, Adi, Zuck)
    """

    def __init__(self, headless: bool = True):
        """Initialize the crawler with Chrome WebDriver."""
        self.driver = None
        self.headless = headless
        self.scraped_data = {
            "metadata": {
                "tool": "Phi Alpha Hacker Group Web Crawler",
                "team": "BAZ (Bill, Adi, Zuck)",
                "founded": "1 CE - Cellular Automata Era",
                "philosophy": "Non dual dual principle - Advaita Vedanta",
                "crawl_started": None,
                "crawl_completed": None,
                "total_pages_scraped": 0,
                "target_domain": None,
            },
            "pages": [],
            "summary": {
                "unique_titles": set(),
                "unique_forms": [],
                "unique_scripts": set(),
                "unique_stylesheets": set(),
                "unique_images": set(),
                "unique_links": set(),
                "api_endpoints_found": set(),
                "emails_found": set(),
                "phone_numbers_found": set(),
            },
        }
        self._setup_driver()

    def _setup_driver(self) -> None:
        """Configure and initialize Chrome WebDriver."""
        chrome_options = Options()

        if self.headless:
            chrome_options.add_argument("--headless=new")

        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-notifications")
        chrome_options.add_argument("--disable-popup-blocking")
        chrome_options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )

        # Disable images for faster loading (optional)
        prefs = {
            "profile.managed_default_content_settings.images": 2,
            "profile.default_content_setting_values.notifications": 2,
        }
        chrome_options.add_experimental_option("prefs", prefs)

        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.set_page_load_timeout(PAGE_LOAD_TIMEOUT)
        self.driver.implicitly_wait(10)

    def _extract_meta_tags(self) -> dict:
        """Extract all meta tags from the page."""
        meta_data = {}

        try:
            meta_tags = self.driver.find_elements(By.TAG_NAME, "meta")
            for meta in meta_tags:
                name = meta.get_attribute("name") or meta.get_attribute("property")
                content = meta.get_attribute("content")
                if name and content:
                    meta_data[name] = content
        except Exception:
            pass

        return meta_data

    def _extract_headings(self) -> dict:
        """Extract all heading elements (h1-h6)."""
        headings = {"h1": [], "h2": [], "h3": [], "h4": [], "h5": [], "h6": []}

        for level in range(1, 7):
            try:
                elements = self.driver.find_elements(By.TAG_NAME, f"h{level}")
                headings[f"h{level}"] = [
                    el.text.strip() for el in elements if el.text.strip()
                ]
            except Exception:
                pass

        return headings

    def _extract_links(self) -> list:
        """Extract all links from the page."""
        links = []

        try:
            anchors = self.driver.find_elements(By.TAG_NAME, "a")
            for anchor in anchors:
                href = anchor.get_attribute("href")
                text = anchor.text.strip()
                title = anchor.get_attribute("title")

                if href:
                    links.append(
                        {
                            "href": href,
                            "text": text[:200] if text else None,
                            "title": title,
                            "is_external": not href.startswith(
                                self.scraped_data["metadata"]["target_domain"]
                            )
                            if href.startswith("http")
                            else False,
                        }
                    )
                    self.scraped_data["summary"]["unique_links"].add(href)
        except Exception:
            pass

        return links

    def _extract_images(self) -> list:
        """Extract all images from the page."""
        images = []

        try:
            img_elements = self.driver.find_elements(By.TAG_NAME, "img")
            for img in img_elements:
                src = img.get_attribute("src")
                alt = img.get_attribute("alt")
                data_src = img.get_attribute("data-src")

                if src or data_src:
                    images.append(
                        {
                            "src": src,
                            "data_src": data_src,
                            "alt": alt,
                            "width": img.get_attribute("width"),
                            "height": img.get_attribute("height"),
                        }
                    )
                    if src:
                        self.scraped_data["summary"]["unique_images"].add(src)
        except Exception:
            pass

        return images

    def _extract_forms(self) -> list:
        """Extract all forms and their inputs."""
        forms = []

        try:
            form_elements = self.driver.find_elements(By.TAG_NAME, "form")
            for form in form_elements:
                form_data = {
                    "action": form.get_attribute("action"),
                    "method": form.get_attribute("method"),
                    "id": form.get_attribute("id"),
                    "name": form.get_attribute("name"),
                    "inputs": [],
                    "buttons": [],
                    "selects": [],
                    "textareas": [],
                }

                # Extract inputs
                inputs = form.find_elements(By.TAG_NAME, "input")
                for inp in inputs:
                    form_data["inputs"].append(
                        {
                            "type": inp.get_attribute("type"),
                            "name": inp.get_attribute("name"),
                            "id": inp.get_attribute("id"),
                            "placeholder": inp.get_attribute("placeholder"),
                            "required": inp.get_attribute("required") is not None,
                        }
                    )

                # Extract buttons
                buttons = form.find_elements(By.TAG_NAME, "button")
                for btn in buttons:
                    form_data["buttons"].append(
                        {
                            "type": btn.get_attribute("type"),
                            "text": btn.text.strip(),
                            "id": btn.get_attribute("id"),
                        }
                    )

                # Extract selects
                selects = form.find_elements(By.TAG_NAME, "select")
                for sel in selects:
                    options = sel.find_elements(By.TAG_NAME, "option")
                    form_data["selects"].append(
                        {
                            "name": sel.get_attribute("name"),
                            "id": sel.get_attribute("id"),
                            "options": [opt.text for opt in options[:10]],
                        }
                    )

                # Extract textareas
                textareas = form.find_elements(By.TAG_NAME, "textarea")
                for ta in textareas:
                    form_data["textareas"].append(
                        {
                            "name": ta.get_attribute("name"),
                            "id": ta.get_attribute("id"),
                            "placeholder": ta.get_attribute("placeholder"),
                        }
                    )

                forms.append(form_data)
                self.scraped_data["summary"]["unique_forms"].append(form_data)
        except Exception:
            pass

        return forms

    def _extract_scripts(self) -> list:
        """Extract all script sources."""
        scripts = []

        try:
            script_elements = self.driver.find_elements(By.TAG_NAME, "script")
            for script in script_elements:
                src = script.get_attribute("src")
                script_type = script.get_attribute("type")

                if src:
                    scripts.append({"src": src, "type": script_type})
                    self.scraped_data["summary"]["unique_scripts"].add(src)
                else:
                    # Inline script - extract first 500 chars
                    inline = script.get_attribute("innerHTML")
                    if inline and len(inline.strip()) > 0:
                        scripts.append(
                            {
                                "inline": True,
                                "type": script_type,
                                "preview": inline[:500] if inline else None,
                            }
                        )
        except Exception:
            pass

        return scripts

    def _extract_stylesheets(self) -> list:
        """Extract all stylesheet links."""
        stylesheets = []

        try:
            link_elements = self.driver.find_elements(By.TAG_NAME, "link")
            for link in link_elements:
                rel = link.get_attribute("rel")
                href = link.get_attribute("href")

                if rel == "stylesheet" and href:
                    stylesheets.append({"href": href})
                    self.scraped_data["summary"]["unique_stylesheets"].add(href)
        except Exception:
            pass

        return stylesheets

    def _extract_tables(self) -> list:
        """Extract all tables from the page."""
        tables = []

        try:
            table_elements = self.driver.find_elements(By.TAG_NAME, "table")
            for table in table_elements:
                table_data = {
                    "id": table.get_attribute("id"),
                    "class": table.get_attribute("class"),
                    "headers": [],
                    "row_count": 0,
                    "sample_data": [],
                }

                # Extract headers
                headers = table.find_elements(By.TAG_NAME, "th")
                table_data["headers"] = [h.text.strip() for h in headers]

                # Extract rows
                rows = table.find_elements(By.TAG_NAME, "tr")
                table_data["row_count"] = len(rows)

                # Get sample data (first 5 rows)
                for row in rows[:5]:
                    cells = row.find_elements(By.TAG_NAME, "td")
                    if cells:
                        table_data["sample_data"].append(
                            [cell.text.strip()[:100] for cell in cells]
                        )

                tables.append(table_data)
        except Exception:
            pass

        return tables

    def _extract_text_content(self) -> dict:
        """Extract main text content from the page."""
        content = {"paragraphs": [], "lists": [], "divs_with_content": []}

        try:
            # Extract paragraphs
            paragraphs = self.driver.find_elements(By.TAG_NAME, "p")
            content["paragraphs"] = [
                p.text.strip()[:500] for p in paragraphs if p.text.strip()
            ][:20]

            # Extract lists
            lists = self.driver.find_elements(By.CSS_SELECTOR, "ul, ol")
            for lst in lists[:10]:
                items = lst.find_elements(By.TAG_NAME, "li")
                list_items = [li.text.strip()[:200] for li in items if li.text.strip()]
                if list_items:
                    content["lists"].append(list_items[:10])

            # Extract main content divs
            main_divs = self.driver.find_elements(
                By.CSS_SELECTOR, "main, article, .content, .main-content, #content"
            )
            for div in main_divs[:3]:
                text = div.text.strip()
                if text:
                    content["divs_with_content"].append(text[:1000])

        except Exception:
            pass

        return content

    def _extract_contact_info(self, page_source: str) -> dict:
        """Extract emails and phone numbers from page source."""
        contact = {"emails": [], "phones": []}

        # Email pattern
        email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
        emails = re.findall(email_pattern, page_source)
        contact["emails"] = list(set(emails))
        for email in emails:
            self.scraped_data["summary"]["emails_found"].add(email)

        # Phone pattern (Indian format)
        phone_pattern = r"(?:\+91[\-\s]?)?(?:\d{10}|\d{5}[\-\s]?\d{5}|\d{4}[\-\s]?\d{3}[\-\s]?\d{3})"
        phones = re.findall(phone_pattern, page_source)
        contact["phones"] = list(set(phones))[:10]
        for phone in phones:
            self.scraped_data["summary"]["phone_numbers_found"].add(phone)

        return contact

    def _extract_api_references(self, page_source: str) -> list:
        """Extract API endpoint references from page source."""
        api_refs = []

        patterns = [
            r"/api/v\d+/[\w\-/]+",
            r"/api/[\w\-/]+",
            r"apiUrl[\"\':\s]+([^\"\'\s,]+)",
            r"endpoint[\"\':\s]+([^\"\'\s,]+)",
        ]

        for pattern in patterns:
            matches = re.findall(pattern, page_source)
            for match in matches:
                if match.startswith("/"):
                    api_refs.append(match)
                    self.scraped_data["summary"]["api_endpoints_found"].add(match)

        return list(set(api_refs))

    def _extract_json_ld(self) -> list:
        """Extract JSON-LD structured data."""
        json_ld_data = []

        try:
            scripts = self.driver.find_elements(
                By.CSS_SELECTOR, 'script[type="application/ld+json"]'
            )
            for script in scripts:
                content = script.get_attribute("innerHTML")
                if content:
                    try:
                        data = json.loads(content)
                        json_ld_data.append(data)
                    except json.JSONDecodeError:
                        pass
        except Exception:
            pass

        return json_ld_data

    def _get_page_hash(self, content: str) -> str:
        """Generate hash of page content for deduplication."""
        return hashlib.md5(content.encode()).hexdigest()

    def scrape_page(self, url: str) -> Optional[dict]:
        """Scrape a single page and return structured data."""
        page_data = {
            "url": url,
            "scraped_at": datetime.now().isoformat(),
            "success": False,
            "error": None,
            "page_info": {},
            "content": {},
        }

        try:
            print(f"  Loading: {url}")
            self.driver.get(url)

            # Wait for page to load
            WebDriverWait(self.driver, PAGE_LOAD_TIMEOUT).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # Allow dynamic content to load
            time.sleep(1)

            page_source = self.driver.page_source

            # Basic page info
            page_data["page_info"] = {
                "title": self.driver.title,
                "current_url": self.driver.current_url,
                "page_hash": self._get_page_hash(page_source),
                "page_source_length": len(page_source),
            }

            # Add title to summary
            if self.driver.title:
                self.scraped_data["summary"]["unique_titles"].add(self.driver.title)

            # Extract all content
            page_data["content"] = {
                "meta_tags": self._extract_meta_tags(),
                "headings": self._extract_headings(),
                "links": self._extract_links(),
                "images": self._extract_images(),
                "forms": self._extract_forms(),
                "scripts": self._extract_scripts(),
                "stylesheets": self._extract_stylesheets(),
                "tables": self._extract_tables(),
                "text_content": self._extract_text_content(),
                "contact_info": self._extract_contact_info(page_source),
                "api_references": self._extract_api_references(page_source),
                "json_ld": self._extract_json_ld(),
            }

            page_data["success"] = True
            print(f"  SUCCESS: {self.driver.title[:50] if self.driver.title else 'No title'}...")

        except TimeoutException:
            page_data["error"] = "Page load timeout"
            print(f"  TIMEOUT: {url}")
        except WebDriverException as e:
            page_data["error"] = f"WebDriver error: {str(e)[:100]}"
            print(f"  ERROR: {str(e)[:50]}...")
        except Exception as e:
            page_data["error"] = f"Unknown error: {str(e)[:100]}"
            print(f"  ERROR: {str(e)[:50]}...")

        return page_data

    def crawl_from_json(self, input_file: str) -> None:
        """Load URLs from JSON file and crawl all pages."""
        print("=" * 70)
        print("PHI ALPHA HACKER GROUP - Web Crawler")
        print("BAZ: Bill, Adi, Zuck")
        print("Founded 1 CE - Cellular Automata in Advaita Vedanta")
        print("=" * 70)
        print()

        # Load discovered URLs
        with open(input_file, "r", encoding="utf-8") as f:
            discovered_data = json.load(f)

        # Collect all unique URLs to crawl
        urls_to_crawl = set()

        # Add all discovered links
        for link in discovered_data.get("all_discovered_links", []):
            urls_to_crawl.add(link)

        # Add hidden paths
        hidden = discovered_data.get("hidden_paths_analysis", {})
        for key in ["xpath_paths", "javascript_paths", "all_hidden_paths"]:
            for path in hidden.get(key, []):
                if path.startswith("http"):
                    urls_to_crawl.add(path)

        # Filter valid URLs
        base_domain = discovered_data.get("target", "")
        valid_urls = [
            url
            for url in urls_to_crawl
            if url.startswith(base_domain)
            and not url.endswith((".js", ".css", ".png", ".jpg", ".gif", ".ico", ".svg", ".woff", ".woff2", ".ttf"))
        ]

        # Remove duplicates and sort
        valid_urls = sorted(set(valid_urls))[:MAX_PAGES]

        print(f"Target: {base_domain}")
        print(f"Total URLs to crawl: {len(valid_urls)}")
        print("-" * 70)

        self.scraped_data["metadata"]["target_domain"] = base_domain
        self.scraped_data["metadata"]["crawl_started"] = datetime.now().isoformat()

        # Crawl each URL
        for idx, url in enumerate(valid_urls, 1):
            print(f"\n[{idx}/{len(valid_urls)}] Crawling...")
            page_data = self.scrape_page(url)

            if page_data:
                self.scraped_data["pages"].append(page_data)
                self.scraped_data["metadata"]["total_pages_scraped"] += 1

            time.sleep(DELAY_BETWEEN_PAGES)

        self.scraped_data["metadata"]["crawl_completed"] = datetime.now().isoformat()

    def save_results(self, output_file: str) -> None:
        """Save scraped data to JSON file."""
        # Convert sets to lists for JSON serialization
        summary = self.scraped_data["summary"]
        summary["unique_titles"] = sorted(list(summary["unique_titles"]))
        summary["unique_scripts"] = sorted(list(summary["unique_scripts"]))
        summary["unique_stylesheets"] = sorted(list(summary["unique_stylesheets"]))
        summary["unique_images"] = sorted(list(summary["unique_images"]))[:100]
        summary["unique_links"] = sorted(list(summary["unique_links"]))[:500]
        summary["api_endpoints_found"] = sorted(list(summary["api_endpoints_found"]))
        summary["emails_found"] = sorted(list(summary["emails_found"]))
        summary["phone_numbers_found"] = sorted(list(summary["phone_numbers_found"]))

        output_path = Path(output_file)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(self.scraped_data, f, indent=2, ensure_ascii=False)

        print(f"\nResults saved to: {output_path.absolute()}")

    def print_summary(self) -> None:
        """Print crawl summary."""
        print("\n" + "=" * 70)
        print("CRAWL SUMMARY - PHI ALPHA HACKER GROUP")
        print("=" * 70)

        meta = self.scraped_data["metadata"]
        summary = self.scraped_data["summary"]

        print(f"Target: {meta['target_domain']}")
        print(f"Crawl Started: {meta['crawl_started']}")
        print(f"Crawl Completed: {meta['crawl_completed']}")
        print(f"Total Pages Scraped: {meta['total_pages_scraped']}")
        print()
        print("Data Extracted:")
        print(f"  - Unique Titles: {len(summary['unique_titles'])}")
        print(f"  - Forms Found: {len(summary['unique_forms'])}")
        print(f"  - Scripts: {len(summary['unique_scripts'])}")
        print(f"  - Stylesheets: {len(summary['unique_stylesheets'])}")
        print(f"  - Images: {len(summary['unique_images'])}")
        print(f"  - Links: {len(summary['unique_links'])}")
        print(f"  - API Endpoints: {len(summary['api_endpoints_found'])}")
        print(f"  - Emails: {len(summary['emails_found'])}")
        print(f"  - Phone Numbers: {len(summary['phone_numbers_found'])}")
        print("=" * 70)

    def close(self) -> None:
        """Close the WebDriver."""
        if self.driver:
            self.driver.quit()


def main() -> None:
    """Main entry point."""
    print()
    print("  ____  _     _      _    _       _           ")
    print(" |  _ \\| |__ (_)    / \\  | |_ __ | |__   __ _ ")
    print(" | |_) | '_ \\| |   / _ \\ | | '_ \\| '_ \\ / _` |")
    print(" |  __/| | | | |  / ___ \\| | |_) | | | | (_| |")
    print(" |_|   |_| |_|_| /_/   \\_\\_| .__/|_| |_|\\__,_|")
    print("                          |_|                 ")
    print()
    print("        H A C K E R   G R O U P")
    print("        BAZ: Bill, Adi, Zuck")
    print("        Founded 1 CE - Advaita Vedanta")
    print()

    crawler = None

    try:
        crawler = PhiAlphaCrawler(headless=True)
        crawler.crawl_from_json(INPUT_FILE)
        crawler.save_results(OUTPUT_FILE)
        crawler.print_summary()
        print(f"\nJSON file ready: {OUTPUT_FILE}")
    except FileNotFoundError:
        print(f"Error: Input file '{INPUT_FILE}' not found.")
        print("Please run url_enumerator.py first to generate discovered URLs.")
    except Exception as e:
        print(f"Error: {e}")
        raise
    finally:
        if crawler:
            crawler.close()


if __name__ == "__main__":
    main()
