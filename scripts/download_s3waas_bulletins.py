import os
import urllib.request

redirect_urls = {
    "data/raw_pdfs/jee_josaa/JEE_Main_Official_Information_Bulletin.pdf": 
        "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFjTgsTwPrKw7lCHpnp8ry0-McKCnVDx26LmFEM2pDIge8U6ywk6z4Iqv0Bjd6V3zxclXDks6y4JtQL7r3XYdeIgBlLXY4XKVDUzJLVIimXyqzks42E2xX7ciQ3T0yc_jcX5QnGjhOjaMWVUe25F-o1R_pxw_Kt84rZ1JoCJ0ya5DHGcdgtraS4ZCnpJBcSqjTgSHYAsgRT-vJMwxsv",
    "data/raw_pdfs/neet/NEET_UG_Official_Information_Bulletin.pdf":
        "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFuTUbgOT7igBtrHlvu3T2eLtbjLkXt3e3DMiXrpnq10xMjlj5wD7mj0bQajmcAJvg6jOTEdb0PfPZYX_FzxMOiYlbuhbSZkLKaW8kaydPO4hzWuihSzAlsPn_NOe1qMBCR6ruzFdfej6l_e4OS2krvFZIyNnrOSCd35F6AJDh7EqvAY1brGkguf7IssrnmK4hWDhFG84UkuHJDLm-3"
}

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

for out_path, url in redirect_urls.items():
    print(f"Resolving and downloading {out_path}...")
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read()
        with open(out_path, 'wb') as f:
            f.write(data)
        print(f"SUCCESS: {out_path} ({len(data)} bytes)")
    except Exception as e:
        print(f"Error downloading {out_path}: {e}")

