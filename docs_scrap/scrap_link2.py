import requests
from bs4 import BeautifulSoup
import json

real_url = "https://learn.microsoft.com/en-us/azure/application-gateway/overview-v2"
pages = []

try:
    response = requests.get(real_url)
    soup = BeautifulSoup(response.text, "html.parser")

    
    main_div = soup.find("main") or soup.find("div", {"id": "main"})
    if main_div is None:
        print("error")
    else:
        for tag in main_div(["script", "style", "nav", "footer", "aside", "form", "button"]):
            tag.decompose()

        main_text = main_div.get_text(separator="\n", strip=True)

        pages.append({
            "url": real_url,
            "title": soup.title.string.strip() if soup.title else "Untitled",
            "content": main_text
        })

except Exception as e:
    print(" Failed to fetch main page")


with open("Gateway_v2.json", "w", encoding="utf-8") as f:
    json.dump(pages, f, ensure_ascii=False, indent=2)
