
import json
import nltk
from nltk.tokenize import sent_tokenize
import sys

# Configuration
CONFIG = {
    "input_file": "cleaned_gatewayv2.json",
    "output_file": "chunk_gatewayv2.json",
    "chunk_size": 5,
    "nltk_punkt": "punkt"
}

def load_json(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as file:
            return json.load(file)
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        sys.exit(1)

def save_json(data, filepath):
    try:
        with open(filepath, 'w', encoding='utf-8') as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"Error saving {filepath}: {e}")
        sys.exit(1)

def chunk_content(code, chunk_size):
    chunked_data = []
    for item in code:
        content = item.get("content", "")
        title = item.get("title", "")
        url = item.get("url", "")
        sentences = sent_tokenize(content)
        for i in range(0, len(sentences), chunk_size):
            chunk_sentences = sentences[i:i+chunk_size]
            chunk_text = " ".join(chunk_sentences)
            chunked_data.append({
                "chunk_id": f"{title[:30]}_{i//chunk_size}",
                "title": title,
                "url": url,
                "chunk_content": chunk_text
            })
    return chunked_data

def main():
    # Ensure NLTK punkt is available
    try:
        nltk.data.find(f'tokenizers/{CONFIG["nltk_punkt"]}')
    except LookupError:
        nltk.download(CONFIG["nltk_punkt"])

    code = load_json(CONFIG["input_file"])
    chunked_data = chunk_content(code, CONFIG["chunk_size"])
    save_json(chunked_data, CONFIG["output_file"])
    print(f"Chunking complete. {len(chunked_data)} chunks written to {CONFIG['output_file']}")

if __name__ == "__main__":
    main()
