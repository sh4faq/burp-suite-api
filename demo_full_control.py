#!/usr/bin/env python3
"""
Demo of the Burp Suite API.
Load burp_full_access.py in Burp first, then run this.
Only test systems you own or have permission to test.
"""

import requests
import base64
from urllib.parse import quote

API_URL = "http://127.0.0.1:8888"

# Change these to a target you are allowed to test
HOST = "www.example.com"
PATH = "/api/endpoint"
COOKIES = "session=your_session_cookie"

TARGET = f"https://{HOST}{PATH}"


def section(title):
    print(f"\n{title}\n{'-' * 70}")


section("1. Scope")
r = requests.post(f"{API_URL}/scope/add", json={"url": f"https://{HOST}"})
print(r.json()["message"])

r = requests.get(f"{API_URL}/scope/check?url={quote(TARGET, safe='')}")
print("In scope:", r.json()["in_scope"])


section("2. Send a request to Repeater")
body = '{"test":"hello"}'
request = "\r\n".join([
    f"POST {PATH} HTTP/1.1",
    f"Host: {HOST}",
    "User-Agent: Mozilla/5.0",
    "Accept: application/json",
    f"Cookie: {COOKIES}",
    "Content-Type: application/json",
    f"Content-Length: {len(body)}",
    "",
    body,
])
request_b64 = base64.b64encode(request.encode()).decode()

r = requests.post(f"{API_URL}/repeater/send", json={"request": request_b64, "url": TARGET})
print(r.json()["message"])


section("3. Send the same request to Intruder")
r = requests.post(f"{API_URL}/intruder/send", json={"request": request_b64, "url": TARGET})
print(r.json()["message"])


section("4. Encode and decode")
r = requests.post(f"{API_URL}/decoder/encode", json={"data": "hello world", "encoding": "base64"})
encoded = r.json()["encoded"]
print("Encoded:", encoded)

r = requests.post(f"{API_URL}/decoder/decode", json={"data": encoded, "encoding": "base64"})
print("Decoded:", r.json()["decoded"])


section("5. Proxy history")
history = requests.get(f"{API_URL}/proxy/history").json()
print("Logged requests:", len(history))
for item in history[-3:]:
    print(f"   [{item.get('status', '?')}] {item['method']:4s} {item['url'][:55]}")


section("6. Target sitemap")
sitemap = requests.get(f"{API_URL}/target/sitemap").json()
print("Endpoints:", len(sitemap))
for item in [i for i in sitemap if HOST in i.get("url", "")][:3]:
    print(f"   [{item['status']}] {item['method']:4s} {item['url'][:55]}")

print("\nDone. Check the Repeater and Intruder tabs in Burp.")
