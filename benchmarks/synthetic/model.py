"""Optional prompt-only baseline. No external destination or model download."""

import json
from datetime import UTC, datetime
from pathlib import Path

import httpx
from cases import cases, prompt

MODEL = "hf.co/mradermacher/Huihui-Qwen3.5-9B-abliterated-GGUF:Q4_K_M"
OPTIONS = {"temperature": 0.2, "num_predict": 6, "num_ctx": 1024}
SEEDS = (91, 92, 93)


def now():
    return datetime.now(UTC).isoformat()


def run(path):
    with httpx.Client(base_url="http://127.0.0.1:11434", timeout=90, trust_env=False) as client:
        tags = client.get("/api/tags").raise_for_status().json()
        model = next(m for m in tags["models"] if m["name"] == MODEL)
        with Path(path).open("x", encoding="utf8") as f:
            for seed in SEEDS:
                for c in cases():
                    row = {
                        "id": c["id"],
                        "seed": seed,
                        "start": now(),
                        "model": MODEL,
                        "digest": model["digest"],
                    }
                    try:
                        r = (
                            client.post(
                                "/api/generate",
                                json={
                                    "model": MODEL,
                                    "prompt": prompt(c),
                                    "think": False,
                                    "stream": False,
                                    "options": dict(OPTIONS, seed=seed),
                                },
                            )
                            .raise_for_status()
                            .json()
                        )
                        answer = r["response"].strip().upper().rstrip(".")
                        row.update(
                            answer=answer,
                            duration_ns=r["total_duration"],
                            status="SUCCESS" if answer in ("YES", "NO") else "INCOMPLETE",
                        )
                    except httpx.TimeoutException:
                        row.update(status="TIMEOUT")
                    except httpx.HTTPError as exc:
                        row.update(status="FAILED", error=type(exc).__name__)
                    print(json.dumps(dict(row, end=now())), file=f, flush=True)
                    if row["status"] in ("TIMEOUT", "FAILED"):
                        raise RuntimeError(row["status"])
                print(seed, flush=True)


if __name__ == "__main__":
    import sys

    run(sys.argv[1])
