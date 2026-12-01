import random
import time

import httpx

BASE = "http://localhost:8000"
codes = []

with httpx.Client(base_url=BASE) as c:
    for i in range(300):
        r = random.random()
        if r < 0.3 or not codes:
            resp = c.post("/shorten", json={"url": f"https://example.com/page/{i}"})
            codes.append(resp.json()["code"])
        elif r < 0.7:
            c.get(f"/{random.choice(codes)}", follow_redirects=False)
        elif r < 0.85:
            c.get(f"/stats/{random.choice(codes)}")
        elif r < 0.95:
            c.get("/does-not-exist")           # 404
        else:
            c.post("/shorten", json={"url": "javascript:alert(1)"})  # 400
        time.sleep(0.2)
print("done")