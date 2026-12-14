import gzip
import urllib.request
import xml.etree.ElementTree as ET

# ඔබට අවශ්‍ය EPG මූලාශ්‍ර ලින්ක් මෙහි ඇතුළත් කර ඇත (Pluto TV + India)
EPG_URLS = [
    "https://github.com/matthuisman/i.mjh.nz/raw/master/PlutoTV/all.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_IN4.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_LK1.xml.gz"
]

root = ET.Element("tv")

for url in EPG_URLS:
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=60) as response:
            raw_data = response.read()
            if url.endswith(".gz"):
                raw_data = gzip.decompress(raw_data)
            tree_root = ET.fromstring(raw_data)
            for child in tree_root:
                root.append(child)
        print(f"Successfully merged: {url}")
    except Exception as e:
        print(f"Error fetching {url}: {e}")

# සියල්ල එකතු කර custom_epg.xml.gz ලෙස සුරැකීම
xml_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)
with gzip.open("custom_epg.xml.gz", "wb") as f:
    f.write(xml_bytes)

print("Saved custom_epg.xml.gz successfully!")
