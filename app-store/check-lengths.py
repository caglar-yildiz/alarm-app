"""Checks the App Store field limits in store-listing.md: python3 app-store/check-lengths.py app-store/store-listing.md"""
import re, sys
text = open(sys.argv[1], encoding='utf-8').read()
limits = {"Name": 30, "Subtitle": 30, "Promotional text": 170, "Keywords": 100}
bad = False
for sec in text.split('\n## ')[1:]:
    loc = sec.split(':')[0]
    row = []
    for field, limit in limits.items():
        value = re.search(rf'\*\*{field}:\*\* (.*)', sec).group(1)
        row.append(f"{field.lower()} {len(value)}" + (" <-- TOO LONG" if len(value) > limit else ""))
        bad |= len(value) > limit
    desc = sec.split('**Description:**\n')[1].split('\n---')[0].strip()
    row.append(f"description {len(desc)}" + (" <-- TOO LONG" if len(desc) > 4000 else ""))
    bad |= len(desc) > 4000
    print(f"{loc:8}", "  ".join(row))
sys.exit(1 if bad else 0)
