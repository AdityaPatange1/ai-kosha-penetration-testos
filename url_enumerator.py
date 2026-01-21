#!/usr/bin/env python3
"""
URL Enumerator for IndiaAI Aikosh Portal.

This script performs directory/endpoint enumeration on the target URL
using standard brute force techniques and deep page source analysis
for authorized security testing.

Author: Security Testing Script
Target: https://aikosh.indiaai.gov.in
"""

import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin, urlparse

import requests
from lxml import etree
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Configuration
BASE_URL = "https://aikosh.indiaai.gov.in"
OUTPUT_FILE = "discovered_urls.json"
TIMEOUT = 10
MAX_WORKERS = 5
DELAY_BETWEEN_REQUESTS = 0.5

# Common endpoints/directories to test
COMMON_ENDPOINTS = [
    "",
    "api",
    "api/v1",
    "api/v2",
    "admin",
    "login",
    "logout",
    "register",
    "signup",
    "signin",
    "auth",
    "authenticate",
    "dashboard",
    "home",
    "index",
    "about",
    "about-us",
    "contact",
    "contact-us",
    "help",
    "faq",
    "faqs",
    "support",
    "docs",
    "documentation",
    "terms",
    "terms-of-service",
    "privacy",
    "privacy-policy",
    "policy",
    "policies",
    "user",
    "users",
    "profile",
    "account",
    "settings",
    "config",
    "configuration",
    "search",
    "browse",
    "explore",
    "discover",
    "catalog",
    "catalogue",
    "data",
    "datasets",
    "dataset",
    "models",
    "model",
    "ai",
    "ml",
    "machine-learning",
    "deep-learning",
    "neural",
    "training",
    "inference",
    "predict",
    "prediction",
    "analytics",
    "analysis",
    "reports",
    "report",
    "statistics",
    "stats",
    "metrics",
    "download",
    "downloads",
    "upload",
    "uploads",
    "files",
    "file",
    "resources",
    "resource",
    "assets",
    "static",
    "media",
    "images",
    "img",
    "css",
    "js",
    "javascript",
    "scripts",
    "fonts",
    "icons",
    "health",
    "healthcheck",
    "health-check",
    "status",
    "ping",
    "version",
    "info",
    "information",
    "news",
    "blog",
    "blogs",
    "posts",
    "articles",
    "events",
    "event",
    "announcements",
    "notifications",
    "gallery",
    "portfolio",
    "projects",
    "project",
    "services",
    "service",
    "products",
    "product",
    "features",
    "feature",
    "tools",
    "tool",
    "utilities",
    "utility",
    "labs",
    "lab",
    "research",
    "publications",
    "papers",
    "whitepaper",
    "whitepapers",
    "case-studies",
    "case-study",
    "use-cases",
    "use-case",
    "examples",
    "example",
    "demo",
    "demos",
    "tutorial",
    "tutorials",
    "guide",
    "guides",
    "learn",
    "learning",
    "courses",
    "course",
    "workshop",
    "workshops",
    "webinar",
    "webinars",
    "community",
    "forum",
    "forums",
    "discussion",
    "discussions",
    "feedback",
    "review",
    "reviews",
    "rating",
    "ratings",
    "comments",
    "partners",
    "partner",
    "collaboration",
    "collaborate",
    "contribute",
    "contributors",
    "team",
    "teams",
    "members",
    "member",
    "developers",
    "developer",
    "vendors",
    "vendor",
    "government",
    "gov",
    "ministry",
    "department",
    "initiative",
    "initiatives",
    "program",
    "programs",
    "scheme",
    "schemes",
    "grants",
    "grant",
    "funding",
    "invest",
    "investment",
    "startups",
    "startup",
    "incubator",
    "accelerator",
    "ecosystem",
    "hub",
    "hubs",
    "center",
    "centre",
    "centers",
    "centres",
    "kosha",
    "aikosh",
    "indiaai",
    "india-ai",
    "national",
    "portal",
    "platform",
    "marketplace",
    "market",
    "store",
    "shop",
    "cart",
    "checkout",
    "payment",
    "payments",
    "billing",
    "invoice",
    "invoices",
    "subscription",
    "subscriptions",
    "plan",
    "plans",
    "pricing",
    "license",
    "licenses",
    "licensing",
    "terms-conditions",
    "tnc",
    "disclaimer",
    "sitemap",
    "sitemap.xml",
    "robots.txt",
    "favicon.ico",
    "manifest.json",
    ".well-known",
    "security.txt",
    "humans.txt",
    "swagger",
    "swagger-ui",
    "api-docs",
    "openapi",
    "graphql",
    "graphiql",
    "rest",
    "restful",
    "v1",
    "v2",
    "v3",
    "latest",
    "current",
    "legacy",
    "old",
    "new",
    "beta",
    "alpha",
    "test",
    "testing",
    "dev",
    "development",
    "staging",
    "prod",
    "production",
    "internal",
    "external",
    "public",
    "private",
    "secure",
    "sandbox",
    "preview",
    "embed",
    "widget",
    "widgets",
    "plugin",
    "plugins",
    "extension",
    "extensions",
    "addon",
    "addons",
    "module",
    "modules",
    "component",
    "components",
    "library",
    "libraries",
    "sdk",
    "sdks",
    "cli",
    "console",
    "terminal",
    "shell",
    "notebook",
    "notebooks",
    "jupyter",
    "colab",
    "playground",
    "sandbox",
    "editor",
    "ide",
    "workspace",
    "workspaces",
    "environment",
    "environments",
    "cluster",
    "clusters",
    "node",
    "nodes",
    "server",
    "servers",
    "instance",
    "instances",
    "container",
    "containers",
    "docker",
    "kubernetes",
    "k8s",
    "cloud",
    "aws",
    "azure",
    "gcp",
    "compute",
    "storage",
    "database",
    "db",
    "redis",
    "cache",
    "cdn",
    "network",
    "networking",
    "security",
    "audit",
    "logs",
    "log",
    "logging",
    "monitor",
    "monitoring",
    "trace",
    "tracing",
    "debug",
    "debugging",
    "error",
    "errors",
    "exception",
    "exceptions",
    "crash",
    "crashes",
    "backup",
    "backups",
    "restore",
    "recovery",
    "migrate",
    "migration",
    "migrations",
    "import",
    "export",
    "sync",
    "async",
    "batch",
    "queue",
    "queues",
    "job",
    "jobs",
    "task",
    "tasks",
    "worker",
    "workers",
    "scheduler",
    "schedule",
    "cron",
    "webhook",
    "webhooks",
    "callback",
    "callbacks",
    "trigger",
    "triggers",
    "action",
    "actions",
    "event",
    "events",
    "stream",
    "streams",
    "feed",
    "feeds",
    "rss",
    "atom",
    "xml",
    "json",
    "csv",
    "pdf",
    "excel",
    "word",
    "document",
    "documents",
    "attachment",
    "attachments",
    "archive",
    "archives",
    "history",
    "changelog",
    "release",
    "releases",
    "update",
    "updates",
    "patch",
    "patches",
    "fix",
    "fixes",
    "hotfix",
    "bugfix",
    "enhancement",
    "enhancements",
    "improvement",
    "improvements",
    "optimization",
    "optimizations",
    "performance",
    "benchmark",
    "benchmarks",
    "test",
    "tests",
    "spec",
    "specs",
    "qa",
    "quality",
    "validation",
    "verification",
    "certification",
    "compliance",
    "audit",
    "governance",
    "risk",
    "assessment",
    "evaluation",
    "criteria",
    "standard",
    "standards",
    "guideline",
    "guidelines",
    "best-practices",
    "recommendation",
    "recommendations",
]


def create_session() -> requests.Session:
    """Create a requests session with retry logic."""
    session = requests.Session()
    retry_strategy = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    session.headers.update(
        {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }
    )
    return session


def extract_paths_with_xpath(html_content: str) -> dict:
    """Extract paths using XPath queries on the parsed HTML."""
    paths = {
        "href_links": [],
        "src_links": [],
        "form_actions": [],
        "data_attributes": [],
        "meta_urls": [],
        "link_tags": [],
        "script_srcs": [],
        "iframe_srcs": [],
        "image_srcs": [],
        "object_data": [],
        "embed_srcs": [],
        "area_hrefs": [],
        "base_hrefs": [],
    }

    try:
        # Parse HTML with lxml
        parser = etree.HTMLParser(recover=True)
        tree = etree.fromstring(html_content.encode("utf-8"), parser)

        if tree is None:
            return paths

        # XPath queries for various URL sources
        xpath_queries = {
            "href_links": "//a/@href",
            "src_links": "//*/@src",
            "form_actions": "//form/@action",
            "data_attributes": "//*/@*[starts-with(name(), 'data-')]",
            "meta_urls": "//meta[@property='og:url']/@content | //meta[@name='twitter:url']/@content",
            "link_tags": "//link/@href",
            "script_srcs": "//script/@src",
            "iframe_srcs": "//iframe/@src",
            "image_srcs": "//img/@src | //img/@data-src | //img/@data-lazy-src",
            "object_data": "//object/@data",
            "embed_srcs": "//embed/@src",
            "area_hrefs": "//area/@href",
            "base_hrefs": "//base/@href",
        }

        for key, xpath in xpath_queries.items():
            try:
                results = tree.xpath(xpath)
                paths[key] = [str(r) for r in results if r]
            except Exception:
                pass

        # Additional XPath for data attributes containing URLs
        try:
            all_data_attrs = tree.xpath("//*/@*[contains(name(), 'url') or contains(name(), 'href') or contains(name(), 'src') or contains(name(), 'path') or contains(name(), 'endpoint') or contains(name(), 'api')]")
            paths["data_attributes"].extend([str(a) for a in all_data_attrs if a])
        except Exception:
            pass

        # Extract ng-href, ng-src for Angular apps
        try:
            angular_attrs = tree.xpath("//*/@ng-href | //*/@ng-src | //*/@ng-include")
            paths["data_attributes"].extend([str(a) for a in angular_attrs if a])
        except Exception:
            pass

        # Extract Vue.js bindings
        try:
            vue_attrs = tree.xpath("//*/@*[starts-with(name(), ':href') or starts-with(name(), ':src') or starts-with(name(), 'v-bind:href') or starts-with(name(), 'v-bind:src')]")
            paths["data_attributes"].extend([str(a) for a in vue_attrs if a])
        except Exception:
            pass

    except Exception as e:
        print(f"XPath parsing error: {e}")

    return paths


def extract_paths_from_javascript(html_content: str) -> list:
    """Extract paths from JavaScript code in the page."""
    js_paths = []

    # Patterns for JavaScript path extraction
    patterns = [
        # API endpoints in fetch/axios calls
        r'fetch\s*\(\s*[\'"]([^\'"]+)[\'"]',
        r'axios\s*\.\s*(?:get|post|put|delete|patch)\s*\(\s*[\'"]([^\'"]+)[\'"]',
        r'\.ajax\s*\(\s*\{[^}]*url\s*:\s*[\'"]([^\'"]+)[\'"]',
        r'\$\.(?:get|post|ajax)\s*\(\s*[\'"]([^\'"]+)[\'"]',

        # Route definitions (React Router, Vue Router, Angular)
        r'path\s*:\s*[\'"]([^\'"]+)[\'"]',
        r'route\s*:\s*[\'"]([^\'"]+)[\'"]',
        r'to\s*:\s*[\'"]([^\'"]+)[\'"]',
        r'href\s*:\s*[\'"]([^\'"]+)[\'"]',
        r'url\s*:\s*[\'"]([^\'"]+)[\'"]',
        r'endpoint\s*:\s*[\'"]([^\'"]+)[\'"]',
        r'baseURL\s*:\s*[\'"]([^\'"]+)[\'"]',
        r'apiUrl\s*:\s*[\'"]([^\'"]+)[\'"]',
        r'API_URL\s*[=:]\s*[\'"]([^\'"]+)[\'"]',
        r'BASE_URL\s*[=:]\s*[\'"]([^\'"]+)[\'"]',

        # Template literals with paths
        r'`(/[^`]*)`',

        # Window.location assignments
        r'window\.location\s*=\s*[\'"]([^\'"]+)[\'"]',
        r'window\.location\.href\s*=\s*[\'"]([^\'"]+)[\'"]',
        r'location\.href\s*=\s*[\'"]([^\'"]+)[\'"]',

        # Router navigation
        r'router\.push\s*\(\s*[\'"]([^\'"]+)[\'"]',
        r'router\.replace\s*\(\s*[\'"]([^\'"]+)[\'"]',
        r'navigate\s*\(\s*[\'"]([^\'"]+)[\'"]',
        r'\$router\.push\s*\(\s*[\'"]([^\'"]+)[\'"]',

        # Next.js/Nuxt.js specific
        r'Link\s+href\s*=\s*[\'"]([^\'"]+)[\'"]',
        r'NuxtLink\s+to\s*=\s*[\'"]([^\'"]+)[\'"]',

        # Generic URL patterns in strings
        r'[\'"]/([\w\-/]+)[\'"]',
        r'[\'"]https?://[^\'"]+[\'"]',
    ]

    for pattern in patterns:
        try:
            matches = re.findall(pattern, html_content, re.IGNORECASE)
            js_paths.extend(matches)
        except Exception:
            pass

    return js_paths


def extract_paths_from_comments(html_content: str) -> list:
    """Extract paths from HTML and JavaScript comments."""
    comment_paths = []

    # HTML comments
    html_comment_pattern = r'<!--(.*?)-->'
    html_comments = re.findall(html_comment_pattern, html_content, re.DOTALL)

    # JavaScript single-line comments
    js_single_comment_pattern = r'//\s*(.+?)$'
    js_single_comments = re.findall(js_single_comment_pattern, html_content, re.MULTILINE)

    # JavaScript multi-line comments
    js_multi_comment_pattern = r'/\*(.*?)\*/'
    js_multi_comments = re.findall(js_multi_comment_pattern, html_content, re.DOTALL)

    all_comments = html_comments + js_single_comments + js_multi_comments

    # Extract URLs/paths from comments
    url_pattern = r'(/[\w\-./]+|https?://[^\s<>"\']+)'
    for comment in all_comments:
        matches = re.findall(url_pattern, comment)
        comment_paths.extend(matches)

    return comment_paths


def extract_paths_from_json(html_content: str) -> list:
    """Extract paths from embedded JSON data in the page."""
    json_paths = []

    # Find JSON-like structures in script tags
    json_patterns = [
        r'<script[^>]*type=["\']application/json["\'][^>]*>(.*?)</script>',
        r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        r'window\.__INITIAL_STATE__\s*=\s*(\{.*?\});',
        r'window\.__NUXT__\s*=\s*(\{.*?\});',
        r'window\.__NEXT_DATA__\s*=\s*(\{.*?\});',
        r'var\s+\w+\s*=\s*(\{[^;]+\});',
        r'const\s+\w+\s*=\s*(\{[^;]+\});',
        r'let\s+\w+\s*=\s*(\{[^;]+\});',
    ]

    for pattern in json_patterns:
        try:
            matches = re.findall(pattern, html_content, re.DOTALL | re.IGNORECASE)
            for match in matches:
                # Try to parse as JSON and extract URLs
                try:
                    data = json.loads(match)
                    json_paths.extend(extract_urls_from_json_object(data))
                except json.JSONDecodeError:
                    # If not valid JSON, try regex extraction
                    url_pattern = r'["\'](/[\w\-./]+)["\']|["\'](https?://[^"\']+)["\']'
                    urls = re.findall(url_pattern, match)
                    for url_tuple in urls:
                        json_paths.extend([u for u in url_tuple if u])
        except Exception:
            pass

    return json_paths


def extract_urls_from_json_object(obj, depth=0) -> list:
    """Recursively extract URLs from JSON object."""
    if depth > 10:  # Prevent infinite recursion
        return []

    urls = []

    if isinstance(obj, dict):
        for key, value in obj.items():
            # Check if key suggests URL
            if any(k in key.lower() for k in ["url", "href", "src", "path", "link", "endpoint", "api", "route"]):
                if isinstance(value, str) and (value.startswith("/") or value.startswith("http")):
                    urls.append(value)
            urls.extend(extract_urls_from_json_object(value, depth + 1))
    elif isinstance(obj, list):
        for item in obj:
            urls.extend(extract_urls_from_json_object(item, depth + 1))
    elif isinstance(obj, str):
        if obj.startswith("/") or obj.startswith("http"):
            urls.append(obj)

    return urls


def extract_paths_from_inline_styles(html_content: str) -> list:
    """Extract URLs from inline styles and CSS."""
    style_paths = []

    # URL patterns in CSS
    css_url_pattern = r'url\s*\(\s*[\'"]?([^\'")\s]+)[\'"]?\s*\)'
    style_paths.extend(re.findall(css_url_pattern, html_content))

    # @import statements
    import_pattern = r'@import\s+[\'"]([^\'"]+)[\'"]'
    style_paths.extend(re.findall(import_pattern, html_content))

    return style_paths


def extract_api_endpoints(html_content: str) -> list:
    """Extract potential API endpoints."""
    api_endpoints = []

    # Common API patterns
    api_patterns = [
        r'/api/v\d+/[\w\-/]+',
        r'/api/[\w\-/]+',
        r'/rest/[\w\-/]+',
        r'/graphql',
        r'/v\d+/[\w\-/]+',
        r'/[\w\-]+/api/[\w\-/]+',
    ]

    for pattern in api_patterns:
        try:
            matches = re.findall(pattern, html_content)
            api_endpoints.extend(matches)
        except Exception:
            pass

    return api_endpoints


def normalize_url(url: str, base_url: str) -> Optional[str]:
    """Normalize and validate URL."""
    if not url or url.startswith("#") or url.startswith("javascript:") or url.startswith("mailto:") or url.startswith("tel:"):
        return None

    # Handle relative URLs
    if url.startswith("/"):
        return urljoin(base_url, url)
    elif url.startswith("http"):
        parsed = urlparse(url)
        base_parsed = urlparse(base_url)
        # Only include URLs from same domain
        if parsed.netloc == base_parsed.netloc or base_parsed.netloc in parsed.netloc:
            return url
        return None
    elif not url.startswith("//"):
        return urljoin(base_url + "/", url)

    return None


def deep_analyze_page(html_content: str, base_url: str) -> dict:
    """Perform deep analysis of page source to find hidden paths."""
    analysis = {
        "xpath_extracted": {},
        "javascript_paths": [],
        "comment_paths": [],
        "json_embedded_paths": [],
        "css_paths": [],
        "api_endpoints": [],
        "all_hidden_paths": set(),
    }

    print("    - Running XPath extraction...")
    analysis["xpath_extracted"] = extract_paths_with_xpath(html_content)

    print("    - Analyzing JavaScript...")
    analysis["javascript_paths"] = extract_paths_from_javascript(html_content)

    print("    - Scanning comments...")
    analysis["comment_paths"] = extract_paths_from_comments(html_content)

    print("    - Parsing embedded JSON...")
    analysis["json_embedded_paths"] = extract_paths_from_json(html_content)

    print("    - Extracting CSS URLs...")
    analysis["css_paths"] = extract_paths_from_inline_styles(html_content)

    print("    - Finding API endpoints...")
    analysis["api_endpoints"] = extract_api_endpoints(html_content)

    # Collect all paths
    all_paths = []

    # From XPath
    for key, paths in analysis["xpath_extracted"].items():
        all_paths.extend(paths)

    # From other sources
    all_paths.extend(analysis["javascript_paths"])
    all_paths.extend(analysis["comment_paths"])
    all_paths.extend(analysis["json_embedded_paths"])
    all_paths.extend(analysis["css_paths"])
    all_paths.extend(analysis["api_endpoints"])

    # Normalize and deduplicate
    for path in all_paths:
        normalized = normalize_url(str(path), base_url)
        if normalized:
            analysis["all_hidden_paths"].add(normalized)

    analysis["all_hidden_paths"] = list(analysis["all_hidden_paths"])

    return analysis


def check_url(session: requests.Session, url: str) -> Optional[dict]:
    """Check if a URL is accessible and return details."""
    try:
        response = session.get(url, timeout=TIMEOUT, allow_redirects=True)

        # Extract title using regex
        title_match = re.search(
            r"<title[^>]*>([^<]+)</title>",
            response.text,
            re.IGNORECASE,
        )
        title = title_match.group(1).strip() if title_match else None

        # Extract meta description
        desc_match = re.search(
            r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)["\']',
            response.text,
            re.IGNORECASE,
        )
        description = desc_match.group(1).strip() if desc_match else None

        # Basic link extraction with regex
        link_pattern = re.compile(
            r'href=["\'](/[^"\']*|https?://aikosh\.indiaai\.gov\.in[^"\']*)["\']',
            re.IGNORECASE,
        )
        found_links = list(set(link_pattern.findall(response.text)))

        return {
            "url": url,
            "status_code": response.status_code,
            "content_type": response.headers.get("Content-Type", ""),
            "content_length": len(response.content),
            "title": title,
            "description": description,
            "final_url": response.url,
            "redirected": response.url != url,
            "links_found": found_links[:50],
            "accessible": True,
            "html_content": response.text,
        }
    except requests.exceptions.Timeout:
        return {"url": url, "error": "Timeout", "accessible": False}
    except requests.exceptions.ConnectionError:
        return {"url": url, "error": "Connection Error", "accessible": False}
    except requests.exceptions.RequestException as e:
        return {"url": url, "error": str(e), "accessible": False}


def enumerate_urls() -> dict:
    """Enumerate all URLs and return results."""
    print(f"Starting URL enumeration for: {BASE_URL}")
    print(f"Total endpoints to test: {len(COMMON_ENDPOINTS)}")
    print("-" * 60)

    session = create_session()
    results = {
        "target": BASE_URL,
        "scan_time": datetime.now().isoformat(),
        "total_endpoints_tested": len(COMMON_ENDPOINTS),
        "accessible_urls": [],
        "inaccessible_urls": [],
        "all_discovered_links": set(),
        "hidden_paths_analysis": {
            "xpath_paths": set(),
            "javascript_paths": set(),
            "comment_paths": set(),
            "json_embedded_paths": set(),
            "css_paths": set(),
            "api_endpoints": set(),
            "all_hidden_paths": set(),
        },
    }

    tested_count = 0
    pages_to_analyze = []

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {}

        for endpoint in COMMON_ENDPOINTS:
            url = urljoin(BASE_URL + "/", endpoint)
            futures[executor.submit(check_url, session, url)] = url
            time.sleep(DELAY_BETWEEN_REQUESTS)

        for future in as_completed(futures):
            tested_count += 1
            result = future.result()

            if result:
                if result.get("accessible") and result.get("status_code", 0) < 400:
                    # Store for later analysis, remove html_content from saved result
                    html_content = result.pop("html_content", "")
                    results["accessible_urls"].append(result)
                    pages_to_analyze.append((result["url"], html_content))

                    print(
                        f"[{tested_count}/{len(COMMON_ENDPOINTS)}] "
                        f"FOUND: {result['url']} -> {result['status_code']}"
                    )

                    for link in result.get("links_found", []):
                        if link.startswith("/"):
                            results["all_discovered_links"].add(urljoin(BASE_URL, link))
                        else:
                            results["all_discovered_links"].add(link)
                else:
                    result.pop("html_content", None)
                    results["inaccessible_urls"].append(result)
                    if tested_count % 50 == 0:
                        print(f"[{tested_count}/{len(COMMON_ENDPOINTS)}] Tested: {result['url']}")

    # Deep analysis of discovered pages
    print("\n" + "=" * 60)
    print("PHASE 2: Deep Page Source Analysis")
    print("=" * 60)

    # Analyze a subset of unique pages (avoid duplicates)
    analyzed_content_hashes = set()
    unique_pages = []

    for url, content in pages_to_analyze:
        content_hash = hash(content[:5000])  # Hash first 5000 chars
        if content_hash not in analyzed_content_hashes:
            analyzed_content_hashes.add(content_hash)
            unique_pages.append((url, content))

    print(f"Analyzing {len(unique_pages)} unique pages for hidden paths...\n")

    for idx, (url, html_content) in enumerate(unique_pages[:10], 1):  # Limit to 10 pages
        print(f"[{idx}/{min(len(unique_pages), 10)}] Analyzing: {url}")
        analysis = deep_analyze_page(html_content, BASE_URL)

        # Collect XPath paths
        for key, paths in analysis["xpath_extracted"].items():
            for path in paths:
                normalized = normalize_url(str(path), BASE_URL)
                if normalized:
                    results["hidden_paths_analysis"]["xpath_paths"].add(normalized)

        # Collect JavaScript paths
        for path in analysis["javascript_paths"]:
            normalized = normalize_url(str(path), BASE_URL)
            if normalized:
                results["hidden_paths_analysis"]["javascript_paths"].add(normalized)

        # Collect comment paths
        for path in analysis["comment_paths"]:
            normalized = normalize_url(str(path), BASE_URL)
            if normalized:
                results["hidden_paths_analysis"]["comment_paths"].add(normalized)

        # Collect JSON embedded paths
        for path in analysis["json_embedded_paths"]:
            normalized = normalize_url(str(path), BASE_URL)
            if normalized:
                results["hidden_paths_analysis"]["json_embedded_paths"].add(normalized)

        # Collect CSS paths
        for path in analysis["css_paths"]:
            normalized = normalize_url(str(path), BASE_URL)
            if normalized:
                results["hidden_paths_analysis"]["css_paths"].add(normalized)

        # Collect API endpoints
        for path in analysis["api_endpoints"]:
            normalized = normalize_url(str(path), BASE_URL)
            if normalized:
                results["hidden_paths_analysis"]["api_endpoints"].add(normalized)

        # Collect all hidden paths
        for path in analysis["all_hidden_paths"]:
            results["hidden_paths_analysis"]["all_hidden_paths"].add(path)

    # Convert sets to sorted lists
    results["all_discovered_links"] = sorted(list(results["all_discovered_links"]))

    for key in results["hidden_paths_analysis"]:
        results["hidden_paths_analysis"][key] = sorted(
            list(results["hidden_paths_analysis"][key])
        )

    return results


def save_results(results: dict, output_file: str) -> None:
    """Save results to JSON file."""
    output_path = Path(output_file)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\nResults saved to: {output_path.absolute()}")


def print_summary(results: dict) -> None:
    """Print summary of results."""
    print("\n" + "=" * 60)
    print("SCAN SUMMARY")
    print("=" * 60)
    print(f"Target: {results['target']}")
    print(f"Scan Time: {results['scan_time']}")
    print(f"Endpoints Tested: {results['total_endpoints_tested']}")
    print(f"Accessible URLs Found: {len(results['accessible_urls'])}")
    print(f"Total Discovered Links: {len(results['all_discovered_links'])}")

    hidden = results["hidden_paths_analysis"]
    print("\nHidden Paths Analysis:")
    print(f"  - XPath Extracted: {len(hidden['xpath_paths'])}")
    print(f"  - JavaScript Paths: {len(hidden['javascript_paths'])}")
    print(f"  - Comment Paths: {len(hidden['comment_paths'])}")
    print(f"  - JSON Embedded Paths: {len(hidden['json_embedded_paths'])}")
    print(f"  - CSS Paths: {len(hidden['css_paths'])}")
    print(f"  - API Endpoints: {len(hidden['api_endpoints'])}")
    print(f"  - Total Hidden Paths: {len(hidden['all_hidden_paths'])}")
    print("=" * 60)


def main() -> None:
    """Main entry point."""
    print("=" * 60)
    print("IndiaAI Aikosh URL Enumerator")
    print("With XPath & Page Source Analysis")
    print("Authorized Security Testing Tool")
    print("=" * 60)
    print()

    try:
        results = enumerate_urls()
        save_results(results, OUTPUT_FILE)
        print_summary(results)
        print(f"\nJSON file ready: {OUTPUT_FILE}")
    except KeyboardInterrupt:
        print("\n\nScan interrupted by user.")
    except Exception as e:
        print(f"\nError during scan: {e}")
        raise


if __name__ == "__main__":
    main()
