# Task: Summarize an Apache-style access log

There is an access log at `/app/access.log` in the working directory. Parse it
and write a small JSON summary report to `/app/report.json`.

## Requirements

Your report must be saved as valid JSON at `/app/report.json` and must
contain exactly these three fields:

- `total_requests` (integer): the total number of log lines in `access.log`.
- `unique_ips` (integer): the number of distinct client IP addresses in
  `access.log`.
- `top_path` (string): the single most frequently requested path in
  `access.log` (the path portion of the request line, e.g. `/index.html`).

Example shape (values are illustrative, not the answer):

```json
{
  "total_requests": 42,
  "unique_ips": 5,
  "top_path": "/index.html"
}
```

## Success criteria

Your solution is correct if and only if:

1. A report is saved as valid JSON at `/app/report.json`.
2. `total_requests` equals the total number of log lines in `access.log`.
3. `unique_ips` equals the number of distinct client IPs in `access.log`.
4. `top_path` equals the most frequently requested path in `access.log`.
