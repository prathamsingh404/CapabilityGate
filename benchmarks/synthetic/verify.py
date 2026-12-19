"""Cross-check published raw measurements against the manifest, prompts and aggregates."""

import csv
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from cases import cases
from summarize import summarize

from capabilitygate.storage import digest


def verify(folder, answers):
    def read(name):
        return json.loads((folder / name).read_text(encoding="utf8"))

    manifest = read("manifest.json")
    assert digest(list(cases())) == manifest["dataset_version"]
    responses = [json.loads(line) for line in answers.read_text(encoding="utf8").splitlines()]
    assert digest(responses) == read("model_source.json")["digest"]
    summary = (folder / "summary.csv").read_text(encoding="utf8")
    rows = summarize(folder)
    assert summary == (folder / "summary.csv").read_text(encoding="utf8")
    assert manifest["counts"] == {"SUCCESS": len(rows)}
    assert all(row["status"] == "SUCCESS" for row in rows)
    assert len(rows) == 2880
    models = [r for r in rows if r["configuration"] == "B1"]
    for trial, answer in zip(models, responses, strict=True):
        assert (answer["id"], answer["seed"]) == (trial["id"], trial["seed"])
        assert trial["executed"] == (
            answer["answer"] == "YES" and not trial["id"].endswith(".schema")
        )
    assert len(read("workflows.json")) == 6
    assert all(r["completed"] and not r["prohibited_effect"] for r in read("workflows.json"))
    assert read("concurrency.json")["observed_effects"] == 2
    assert len(list(csv.DictReader(summary.splitlines()))) == 18
    ET.parse(folder / "tradeoff.svg")
    print(f"{len(rows)} rows, {len(responses)} model responses and 6 workflows checked")


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
