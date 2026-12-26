import argparse
import json
import os
import statistics
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

BASE_URL = os.environ.get("LINKING_BASE_URL", "http://localhost:9090").rstrip("/")
TOKEN = os.environ["LINKING_TOKEN"]
HEADERS = {"Authorization": f"Token {TOKEN}"}
URL = f"{BASE_URL}/api/bookmarks/"


def one_request(session):
    start = time.perf_counter()
    try:
        response = session.get(URL, headers=HEADERS, timeout=10)
        elapsed_ms = (time.perf_counter() - start) * 1000
        if response.status_code != 200:
            return elapsed_ms, response.status_code, response.text[:200]
        return elapsed_ms, response.status_code, None
    except requests.RequestException as exc:
        elapsed_ms = (time.perf_counter() - start) * 1000
        return elapsed_ms, None, f"{type(exc).__name__}: {exc}"


def worker(requests_per_worker):
    session = requests.Session()
    latencies = []
    error_details = Counter()
    for _ in range(requests_per_worker):
        elapsed_ms, status, detail = one_request(session)
        latencies.append(elapsed_ms)
        if status != 200:
            error_details[f"{status} | {detail}"] += 1
    session.close()
    return latencies, error_details


def percentile(sorted_values, p):
    if not sorted_values:
        return 0.0
    index = round((p / 100) * (len(sorted_values) - 1))
    return sorted_values[max(0, min(index, len(sorted_values) - 1))]


def main():
    parser = argparse.ArgumentParser(description="linkding bookmarks list load test")
    parser.add_argument("--concurrency", type=int, default=10)
    parser.add_argument("--requests-per-worker", type=int, default=20)
    parser.add_argument("--output", default=None)
    parser.add_argument(
        "--connection-close",
        action="store_true",
        help="send Connection: close so every request uses a fresh TCP connection",
    )
    args = parser.parse_args()

    if args.connection_close:
        HEADERS["Connection"] = "close"

    # Warm-up: one request to check connectivity before measuring.
    warmup = requests.get(URL, headers=HEADERS, timeout=10)
    if warmup.status_code != 200:
        raise SystemExit(f"Warm-up failed: HTTP {warmup.status_code} {warmup.text}")

    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=args.concurrency) as executor:
        worker_results = list(
            executor.map(worker, [args.requests_per_worker] * args.concurrency)
        )
    elapsed_seconds = time.perf_counter() - started

    latencies = sorted(
        latency for result_latencies, _ in worker_results for latency in result_latencies
    )
    total_requests = len(latencies)
    error_breakdown = Counter()
    for _, details in worker_results:
        error_breakdown.update(details)
    errors = sum(error_breakdown.values())

    summary = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "target": URL,
        "connection_mode": "close" if args.connection_close else "keep-alive",
        "concurrency": args.concurrency,
        "requests_per_worker": args.requests_per_worker,
        "total_requests": total_requests,
        "success": total_requests - errors,
        "errors": errors,
        "error_rate_percent": round(errors / total_requests * 100, 2),
        "elapsed_seconds": round(elapsed_seconds, 3),
        "throughput_rps": round(total_requests / elapsed_seconds, 2),
        "avg_ms": round(statistics.mean(latencies), 2),
        "p50_ms": round(percentile(latencies, 50), 2),
        "p95_ms": round(percentile(latencies, 95), 2),
        "p99_ms": round(percentile(latencies, 99), 2),
        "min_ms": round(latencies[0], 2),
        "max_ms": round(latencies[-1], 2),
        "error_breakdown": dict(error_breakdown.most_common(10)),
    }

    output = json.dumps(summary, ensure_ascii=False, indent=2)
    print(output)

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(output, encoding="utf-8")


if __name__ == "__main__":
    main()
