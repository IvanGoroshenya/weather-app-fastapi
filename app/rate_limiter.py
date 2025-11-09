from collections import defaultdict, deque
from time import time

request_logs = defaultdict(deque)
RATE_LIMIT = 30
WINDOW = 60

async def is_rate_limited(ip: str) -> bool:
    now = time()
    logs = request_logs[ip]
    while logs and logs[0] < now - WINDOW:
        logs.popleft()
    return len(logs) >= RATE_LIMIT

async def record_request(ip: str):
    request_logs[ip].append(time())