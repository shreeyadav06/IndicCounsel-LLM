import os
import urllib.request
import urllib.parse
import re

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

josaa_urls = [
    ("JoSAA_2026_Business_Rules_and_Process.pdf", "https://cdnbbsr.s3waas.gov.in/s313111c20aee51aeb480ecbd988cd8cc9/uploads/2026/06/202606041084821469.pdf"),
    ("JoSAA_2026_Seat_Allocation_Schedule.pdf", "https://cdnbbsr.s3waas.gov.in/s313111c20aee51aeb480ecbd988cd8cc9/uploads/2026/07/202607211025780653.pdf"),
    ("IITK_Admission_Olympiads_Rules.pdf", "https://www.iitk.ac.in/doaa/data/Notification-Admission-through-Olympiads2627.pdf")
]

mcc_urls = [
    ("MCC_NEET_UG_Counselling_Information_Bulletin.pdf", "https://cdnbbsr.s3waas.gov.in/s3e0f7a4d0ef9b84b83b693bbf3feb8e6e/uploads/2026/09/20260927261931081.pdf"),
    ("MCC_NEET_UG_Seat_Matrix_and_Allotment.pdf", "https://cdnbbsr.s3waas.gov.in/s3e0f7a4d0ef9b84b83b693bbf3feb8e6e/uploads/2026/10/202610101929874945.pdf"),
    ("MCC_NEET_UG_Stray_Vacancy_Allotment_Cutoff.pdf", "https://cdnbbsr.s3waas.gov.in/s3e0f7a4d0ef9b84b83b693bbf3feb8e6e/uploads/2026/11/202611171489708965.pdf")
]

def download_file(url, out_path):
    print(f"Downloading {url} -> {out_path}...")
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=45) as resp:
        data = resp.read()
    with open(out_path, 'wb') as f:
        f.write(data)
    print(f"-> SUCCESS: {os.path.basename(out_path)} ({len(data)} bytes)")

if __name__ == "__main__":
    j_dir = "data/raw_pdfs/jee_josaa"
    n_dir = "data/raw_pdfs/neet"
    os.makedirs(j_dir, exist_ok=True)
    os.makedirs(n_dir, exist_ok=True)

    for name, url in josaa_urls:
        p = os.path.join(j_dir, name)
        try:
            download_file(url, p)
        except Exception as e:
            print(f"Failed {name}: {e}")

    for name, url in mcc_urls:
        p = os.path.join(n_dir, name)
        try:
            download_file(url, p)
        except Exception as e:
            print(f"Failed {name}: {e}")
