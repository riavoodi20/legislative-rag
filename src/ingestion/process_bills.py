from pathlib import Path
from bs4 import BeautifulSoup
import json
import re


RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

def extract_text_from_html(html_content):
    """
    Extract clean text from HTML bill content.
    
    Args:
        html_content: Raw HTML string
        
    Returns:
        Cleaned text string
    """

    soup = BeautifulSoup(html_content, 'html.parser')
    
    for script in soup(["script", "style"]):
        script.decompose()
    
    text = soup.get_text()
    
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = '\n'.join(chunk for chunk in chunks if chunk)
    
    return text

def chunk_text(text, chunk_size=1000, chunk_overlap=200):
    """
    Split text into overlapping chunks.
    
    Args:
        text: Text to chunk
        chunk_size: Target size of each chunk (in characters)
        chunk_overlap: How much chunks should overlap
        
    Returns:
        List of text chunks
    """
    chunks = []
    start = 0
    text_length = len(text)
    
    while start < text_length:
        
        end = start + chunk_size
        chunk = text[start:end]
        
        
        if end < text_length:
            
            last_period = chunk.rfind('.')
            last_newline = chunk.rfind('\n')
            break_point = max(last_period, last_newline)
            
            if break_point > chunk_size * 0.5:  
                chunk = chunk[:break_point + 1]
                end = start + break_point + 1
        
        chunks.append(chunk.strip())
        
    
        start = end - chunk_overlap
        
        if start >= text_length:
            break
    
    return chunks

def process_bill(html_file):
    """
    Process a single bill file.
    
    Args:
        html_file: Path to HTML file
        
    Returns:
        Dict with bill metadata and chunks
    """
    

    html_content = html_file.read_text(encoding='utf-8')
    
    text = extract_text_from_html(html_content)
    
    chunks = chunk_text(text, chunk_size=1000, chunk_overlap=200)
    
    bill_id = html_file.stem  # e.g., "AB_1" from "AB_1.html"
    
    result = {
        "bill_id": bill_id,
        "source_file": html_file.name,
        "total_chunks": len(chunks),
        "chunks": [
            {
                "chunk_id": i,
                "text": chunk,
                "metadata": {
                    "bill_id": bill_id,
                    "chunk_index": i,
                    "total_chunks": len(chunks)
                }
            }
            for i, chunk in enumerate(chunks)
        ]
    }
    
    print(f"Extracted {len(chunks)} chunks from {bill_id}")
    
    return result

def main():
    """Process all bills in data/raw/"""
    print("Processing California Bills")
    print()
    
    # Find all HTML files
    html_files = list(RAW_DIR.glob("*.html"))
    
    if not html_files:
        print("No HTML files found in data/raw/")
        print(" Run download_bills.py first!")
        return
    
    print(f"Found {len(html_files)} bill(s) to process")
    print()
    
    all_results = []
    
    for html_file in html_files:
        result = process_bill(html_file)
        all_results.append(result)
        
        output_file = PROCESSED_DIR / f"{result['bill_id']}_chunks.json"
        output_file.write_text(json.dumps(result, indent=2), encoding='utf-8')
    
    print()
    print(f"Processed {len(all_results)} bills")
    print(f"Saved chunks to: {PROCESSED_DIR.absolute()}")
    
    print()
    print("Summary:")
    for result in all_results:
        print(f"  {result['bill_id']}: {result['total_chunks']} chunks")

if __name__ == "__main__":
    main()