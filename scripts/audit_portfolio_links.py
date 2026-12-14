import os
import re

files_to_check = ["README.md", "index.html"]
missing_local = []
malformed_urls = []

for fname in files_to_check:
    if not os.path.exists(fname):
        print(f"MISSING FILE: {fname}")
        continue
    with open(fname, "r") as f:
        content = f.read()

    # Check Markdown links/images [text](target) and HTML href/src="target"
    md_targets = re.findall(r'\]\(([^)]+)\)', content)
    html_targets = re.findall(r'(?:href|src)="([^"]+)"', content)

    for target in md_targets + html_targets:
        clean = target.split("#")[0].strip()
        if not clean or clean.startswith("mailto:"):
            continue
        if clean.startswith("http://") or clean.startswith("https://"):
            if "https://https://" in clean or clean in ("https://github.io", "https://github.com", "https://shields.io"):
                malformed_urls.append((fname, clean))
        else:
            if not os.path.exists(clean):
                missing_local.append((fname, clean))

print("=== Portfolio Link & Asset Audit ===")
print(f"Missing local paths: {len(missing_local)}")
for src, path in missing_local:
    print(f"  [BROKEN LOCAL] {src} -> {path}")

print(f"Malformed external URLs: {len(malformed_urls)}")
for src, url in malformed_urls:
    print(f"  [BAD URL]      {src} -> {url}")

if not missing_local and not malformed_urls:
    print("ALL CLEAR: 0 broken local files and 0 malformed URLs across README.md and index.html!")
