import json
import re
from collections import Counter
from pathlib import Path

REPORT_PATH = Path("/app/report.json")
LOG_PATH = Path("/app/access.log")


def _expected_stats():
    """Independently recompute the expected stats from access.log.

    Deliberately re-implemented here (not imported from solve.py) so a bug
    shared between the oracle and the test can't rubber-stamp itself.
    """
    paths, ips, total = Counter(), set(), 0
    with open(LOG_PATH) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total += 1
            ips.add(line.split()[0])
            m = re.search(r'"(?:GET|POST|PUT|DELETE|HEAD|PATCH) (\S+) ', line)
            if m:
                paths[m.group(1)] += 1
    top_path = paths.most_common(1)[0][0]
    return total, len(ips), top_path


def _load_report():
    assert REPORT_PATH.exists(), "no report.json found at /app/report.json"
    with open(REPORT_PATH) as f:
        return json.load(f)


def test_criterion_1_report_is_valid_json():
    """instruction.md criterion 1: a report is saved as valid JSON at /app/report.json."""
    data = _load_report()
    assert isinstance(data, dict), "report.json must contain a JSON object"


def test_criterion_2_total_requests_correct():
    """instruction.md criterion 2: total_requests equals the total number of log lines."""
    expected_total, _, _ = _expected_stats()
    data = _load_report()
    assert "total_requests" in data, "report.json missing 'total_requests'"
    assert data["total_requests"] == expected_total, (
        f"expected total_requests={expected_total}, got {data['total_requests']}"
    )


def test_criterion_3_unique_ips_correct():
    """instruction.md criterion 3: unique_ips equals the number of distinct client IPs."""
    _, expected_unique_ips, _ = _expected_stats()
    data = _load_report()
    assert "unique_ips" in data, "report.json missing 'unique_ips'"
    assert data["unique_ips"] == expected_unique_ips, (
        f"expected unique_ips={expected_unique_ips}, got {data['unique_ips']}"
    )


def test_criterion_4_top_path_correct():
    """instruction.md criterion 4: top_path equals the most frequently requested path."""
    _, _, expected_top_path = _expected_stats()
    data = _load_report()
    assert "top_path" in data, "report.json missing 'top_path'"
    assert data["top_path"] == expected_top_path, (
        f"expected top_path={expected_top_path!r}, got {data['top_path']!r}"
    )
