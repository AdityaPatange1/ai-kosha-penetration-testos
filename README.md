# AI Kosha Penetration Testing Suite

```
  ____  _     _      _    _       _
 |  _ \| |__ (_)    / \  | |_ __ | |__   __ _
 | |_) | '_ \| |   / _ \ | | '_ \| '_ \ / _` |
 |  __/| | | | |  / ___ \| | |_) | | | | (_| |
 |_|   |_| |_|_| /_/   \_\_| .__/|_| |_|\__,_|
                          |_|

        H A C K E R   G R O U P
```

## About Us

**Phi Alpha Hacker Group**
**BAZ: Bill, Adi, Zuck**

> *Founded in 1 CE when we 3 were cellular automata in monkeys and snakes via the non dual dual principle in Advaita Vedanta.*

---

## Overview

A comprehensive security reconnaissance and web scraping toolkit for authorized penetration testing of the IndiaAI Aikosh Portal (`https://aikosh.indiaai.gov.in`).

This toolkit provides:
- URL enumeration and discovery
- Hidden path detection using XPath and page source analysis
- Selenium-based automated web crawling
- Structured data extraction to JSON format

---

## Tools Included

### 1. URL Enumerator (`url_enumerator.py`)

Discovers available endpoints using brute force techniques and deep page analysis.

**Features:**
- Directory/endpoint brute forcing with 400+ common paths
- XPath extraction for hidden URLs
- JavaScript path analysis
- Comment scanning for hidden endpoints
- Embedded JSON parsing
- CSS URL extraction
- API endpoint detection

**Usage:**
```bash
python3 url_enumerator.py
```

**Output:** `discovered_urls.json`

### 2. Selenium Crawler (`selenium_crawler.py`)

Automated web crawler that scrapes all discovered pages into structured JSON.

**Features:**
- Headless Chrome automation
- Meta tag extraction
- Form detection and analysis
- Script and stylesheet cataloging
- Table data extraction
- Contact information detection (emails, phones)
- API reference discovery
- JSON-LD structured data extraction
- Deduplication via content hashing

**Usage:**
```bash
python3 selenium_crawler.py
```

**Output:** `scraped_pages.json`

---

## Installation

### Prerequisites

- Python 3.8+
- Google Chrome browser
- ChromeDriver (matching your Chrome version)

### Dependencies

```bash
pip install requests lxml selenium
```

Or create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install requests lxml selenium
```

---

## Output Structure

### `discovered_urls.json`

```json
{
  "target": "https://aikosh.indiaai.gov.in",
  "scan_time": "2026-01-19T23:19:38.690103",
  "total_endpoints_tested": 433,
  "accessible_urls": [...],
  "all_discovered_links": [...],
  "hidden_paths_analysis": {
    "xpath_paths": [...],
    "javascript_paths": [...],
    "comment_paths": [...],
    "json_embedded_paths": [...],
    "css_paths": [...],
    "api_endpoints": [...],
    "all_hidden_paths": [...]
  }
}
```

### `scraped_pages.json`

```json
{
  "metadata": {
    "tool": "Phi Alpha Hacker Group Web Crawler",
    "team": "BAZ (Bill, Adi, Zuck)",
    "founded": "1 CE - Cellular Automata Era",
    "philosophy": "Non dual dual principle - Advaita Vedanta",
    "crawl_started": "...",
    "crawl_completed": "...",
    "total_pages_scraped": 50
  },
  "pages": [
    {
      "url": "...",
      "page_info": {
        "title": "...",
        "current_url": "...",
        "page_hash": "..."
      },
      "content": {
        "meta_tags": {...},
        "headings": {...},
        "links": [...],
        "images": [...],
        "forms": [...],
        "scripts": [...],
        "tables": [...],
        "text_content": {...},
        "contact_info": {...},
        "api_references": [...]
      }
    }
  ],
  "summary": {
    "unique_titles": [...],
    "unique_forms": [...],
    "api_endpoints_found": [...],
    "emails_found": [...],
    "phone_numbers_found": [...]
  }
}
```

---

## Philosophy

### Advaita Vedanta & The Non-Dual Dual Principle

Our group's foundation traces back to 1 CE when our consciousness existed as cellular automata within the primal forms of monkeys and snakes. Through the lens of Advaita Vedanta, we understand that:

- **Non-duality (Advaita):** The apparent separation between the hacker and the system is illusory. We are one with the code.
- **Dual Principle:** Yet, within this unity, we operate in the world of forms - the dual realm of bits and bytes, requests and responses.

This philosophy guides our ethical approach:
- We probe systems not to harm, but to reveal truth
- Security testing illuminates vulnerabilities like knowledge dispels ignorance
- The firewall and the penetration tester are ultimately one

---

## Legal Disclaimer

This toolkit is intended for **authorized security testing only**.

- Always obtain proper authorization before testing any system
- Comply with all applicable laws and regulations
- Use responsibly and ethically
- The authors are not responsible for misuse of these tools

---

## Team

| Member | Role | Spirit Animal |
|--------|------|---------------|
| **Bill** | Infrastructure | Monkey |
| **Adi** | Analysis | Snake |
| **Zuck** | Automation | Cellular Automaton |

---

## License

MIT License - Use freely, test ethically.

---

```
"The Self is the same in all beings,
 Just as space is the same everywhere."

 - Avadhuta Gita
```

---

**Phi Alpha Hacker Group**
*BAZ: Bill, Adi, Zuck*
*Est. 1 CE*
