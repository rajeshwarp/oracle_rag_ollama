import json
import nltk
nltk.download('punkt_tab')
from nltk.tokenize import sent_tokenize

with open("cleaned_jmeter.json", 'r', encoding='utf-8') as file:
    code = json.load(file)

chunked_data = []

for item in code:
    content = item.get("content", "")
    title = item.get("title", "")
    url = item.get("url", "")

    sentences = sent_tokenize(content)
    chunk_size = 6


    for i in range(0, len(sentences), chunk_size):
        chunk_sentences = sentences[i:i+chunk_size]
        chunk_text = " ".join(chunk_sentences)
        chunked_data.append(
            {
            "chunk_id": f"{title[:30]}_{i//chunk_size}",
            "title": title,
            "url": url,
            "chunk_content": chunk_text
        }
        )

with open('chunk_jmeter.json', 'w', encoding='utf-8') as file:
    json.dump(chunked_data, file, indent=4, ensure_ascii=False)
