import requests
from pathlib import Path
import time

DATA_DIR = Path("data/raw")
DATA_DIR.mkdir(parents=True, exist_ok=True)


SAMPLE_BILLS = [
    "AB_1", 
    "AB_10",
    "SB_1"
]

def download_bill_text(bill_id, session="20232024"):
    """
    Download the text of a California bill.
    
    Args:
        bill_id: Bill identifier like "AB_1" or "SB_10"
        session: Legislative session (e.g., "20232024" for 2023-2024)
    
    Returns:
        True if successful, False otherwise
    """
    
    url = f"https://leginfo.legislature.ca.gov/faces/billNavClient.xhtml?bill_id={session}{bill_id}"
    
    
    try:
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            output_file = DATA_DIR / f"{bill_id}.html"
            output_file.write_text(response.text, encoding='utf-8')
            print(f"Saved {bill_id} to {output_file}")
            return True
        else:
            print(f"✗ Failed to download {bill_id}: Status {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ Error downloading {bill_id}: {e}")
        return False

def main():
    """Download sample bills for testing."""
    print("Downloading Sample California Bills")
    print()
    
    success_count = 0
    
    for bill_id in SAMPLE_BILLS:
        if download_bill_text(bill_id):
            success_count += 1
        time.sleep(1)
        print()
    

    print(f"Downloaded {success_count}/{len(SAMPLE_BILLS)} bills successfully")
    print(f"Files saved to: {DATA_DIR.absolute()}")

if __name__ == "__main__":
    main()