"""Cross-check the literature artifacts. --online fetches only public arXiv IDs."""

import argparse
import csv
import json
import re
import time
import urllib.request
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent


def check(condition: bool, detail: str) -> None:
    if not condition:
        raise ValueError(detail)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true")
    online = parser.parse_args().online
    entries = [
        json.loads(line)
        for line in (ROOT / "sources.jsonl").read_text(encoding="utf8").splitlines()
    ]
    with (ROOT / "paper_inventory.csv").open(encoding="utf8") as file:
        rows = list(csv.DictReader(file))
    bib = (ROOT / "bibliography.bib").read_text(encoding="utf8")
    reviewed = 0
    ids = {}
    for row, entry in zip(rows, entries, strict=True):
        for field in ("title", "source_id", "canonical_url", "review_depth"):
            check(row[field] == entry[field], f"Mismatch in {field}")
        key = row["source_id"].removeprefix("ARX-")
        check(bool(re.fullmatch(r"[0-9]{4}\.[0-9]{5}", key)), key)
        version = row["version"]
        check(version.isdecimal(), version)
        code = f"{key}v{version}"
        check(row["canonical_url"] == "https://arxiv.org/abs/" + code, key)
        check(code not in ids and entry["authors"], key)
        ids[code] = entry
        if row["disposition"] == "reviewed":
            reviewed += 1
            note = (ROOT / "paper_notes" / f"{key}.md").read_text(encoding="utf8")
            check(entry["title"] in note and entry["canonical_url"] in note, key)
            check(entry["canonical_url"] in bib and entry["verified_claims"], key)
    check(0 < reviewed == bib.count("@misc{"), "Bibliography count")
    print(f"{len(ids)} unique records, {reviewed} linked notes and bibliography entries")
    if online:
        for offset in range(0, len(ids), 80):
            if offset:
                time.sleep(3.2)
            group = list(ids)[offset : offset + 80]
            url = "https://export.arxiv.org/api/query?max_results=80&id_list="
            with urllib.request.urlopen(url + ",".join(group), timeout=45) as response:
                feed = ElementTree.fromstring(response.read(4_000_000))
            seen = set()
            for paper in feed.findall("{*}entry"):
                name = paper.findtext("{*}id", "").split("/")[-1]
                title = " ".join(paper.findtext("{*}title", "").split())
                authors = [a.findtext("{*}name") for a in paper.findall("{*}author")]
                check(name in group and ids[name]["title"] == title, name)
                check(ids[name]["authors"] == authors, name)
                check(bool(paper.findtext("{*}summary")), name)
                seen.add(name)
            check(seen == set(group), f"Missing entries {set(group) - seen}")
        print(f"arXiv confirmed titles, authors and abstract presence for {len(ids)} IDs")


if __name__ == "__main__":
    main()
