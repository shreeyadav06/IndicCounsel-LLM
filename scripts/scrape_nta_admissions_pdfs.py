import os
import urllib.request
import urllib.parse
import re

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

def download_file(url, out_path):
    print(f"Downloading {url} -> {out_path}...")
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=45) as resp:
        data = resp.read()
    with open(out_path, 'wb') as f:
        f.write(data)
    print(f"-> SUCCESS: {os.path.basename(out_path)} ({len(data)} bytes)")
    return len(data)

def scrape_pdfs_from_page(page_url, base_url=None):
    if not base_url:
        base_url = page_url
    try:
        req = urllib.request.Request(page_url, headers=HEADERS)
        html = urllib.request.urlopen(req, timeout=15).read().decode('utf-8', errors='ignore')
        pattern = r'href=[\'"]([^\'"]+\.pdf)[\'"]'
        links = re.findall(pattern, html, re.IGNORECASE)
        return list(set(urllib.parse.urljoin(base_url, l) for l in links))
    except Exception as e:
        print(f"Failed to scrape {page_url}: {e}")
        return []

if __name__ == "__main__":
    jee_dir = "data/raw_pdfs/jee_josaa"
    neet_dir = "data/raw_pdfs/neet"
    os.makedirs(jee_dir, exist_ok=True)
    os.makedirs(neet_dir, exist_ok=True)

    # 1. NTA portal downloads (exams.nta.ac.in)
    # JEE Main
    jee_links = scrape_pdfs_from_page("https://exams.nta.ac.in/JEE-MAIN/")
    print(f"Found {len(jee_links)} PDFs on NTA JEE Main:")
    for link in jee_links:
        fname = os.path.basename(urllib.parse.urlparse(link).path)
        if any(k in fname.lower() or k in link.lower() for k in ['bulletin', 'information', 'public', 'notice']):
            out = os.path.join(jee_dir, f"JEE_Main_{fname}")
            try:
                download_file(link, out)
            except Exception as e:
                print(f"Failed {link}: {e}")

    # NEET UG
    neet_links = scrape_pdfs_from_page("https://exams.nta.ac.in/NEET/")
    print(f"\nFound {len(neet_links)} PDFs on NTA NEET:")
    for link in neet_links:
        fname = os.path.basename(urllib.parse.urlparse(link).path)
        if any(k in fname.lower() or k in link.lower() for k in ['bulletin', 'information', 'public', 'notice', 'scheme']):
            out = os.path.join(neet_dir, f"NTA_NEET_{fname}")
            try:
                download_file(link, out)
            except Exception as e:
                print(f"Failed {link}: {e}")

    # JEE Advanced
    jeeadv_links = scrape_pdfs_from_page("https://jeeadv.ac.in/brochure.html", "https://jeeadv.ac.in/")
    print(f"\nFound {len(jeeadv_links)} PDFs on JEE Advanced:")
    for link in jeeadv_links:
        fname = os.path.basename(urllib.parse.urlparse(link).path)
        if 'brochure' in fname.lower() or 'information' in fname.lower() or 'rule' in fname.lower():
            out = os.path.join(jee_dir, f"JEE_Advanced_{fname}")
            try:
                download_file(link, out)
            except Exception as e:
                print(f"Failed {link}: {e}")

