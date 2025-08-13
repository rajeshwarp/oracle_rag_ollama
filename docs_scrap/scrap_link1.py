import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import json

base_url = "https://jmeter.apache.org/usermanual/"
start_url = "https://jmeter.apache.org/usermanual/index.html"

scraped_pages = []

def clean_content(html_text):
    soup = BeautifulSoup(html_text, "html.parser")
    content_div = soup.find("div", {"id": "content"})

    if not content_div:
        return None 

    
    for tag in content_div(["script", "style", "nav", "footer", "aside", "form", "button"]):
        tag.decompose()

    text = content_div.get_text(separator="\n", strip=True)
    return text


try:
    response = requests.get(start_url)
    cleaned = clean_content(response.text)
    if cleaned:
        scraped_pages.append({
            "title": "JMeter User Manual - Index",
            "url": start_url,
            "content": cleaned
        })
except Exception as e:
    print("Failed to fetch main page:")

#  internal links
internal_links = set()

soup = BeautifulSoup(response.text, "html.parser")
for link in soup.find_all("a"):
    href = link.get("href")
    if not href or href.startswith(("#", "mailto:", "javascript:")):
        continue

    full_url = urljoin(base_url, href)
    if urlparse(full_url).netloc == urlparse(base_url).netloc:
        internal_links.add((link.get_text(strip=True) or "Untitled", full_url))

for text, url in sorted(internal_links):
    try:
        response = requests.get(url)
        cleaned = clean_content(response.text)
        if cleaned:
            scraped_pages.append({
                "title": text,
                "url": url,
                "content": cleaned
            })
    except Exception as e:
        print(" Failed to fetch ")

with open("jmeter_docs.json", "w", encoding="utf-8") as f:
    json.dump(scraped_pages, f, ensure_ascii=False, indent=2)
