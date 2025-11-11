#!/usr/bin/env python3
"""
Demo: Full Control of Burp Suite
Shows what I can do with complete access
"""

import requests
import base64
from urllib.parse import quote

API_URL = "http://127.0.0.1:8888"

print("=" * 70)
print("BURP SUITE FULL CONTROL - LIVE DEMO")
print("=" * 70)

# 1. SCOPE MANAGEMENT
print("\n[1] SCOPE MANAGEMENT")
print("-" * 70)

# Add target to scope
r = requests.post(f'{API_URL}/scope/add', json={'url': 'https://www.mintmobile.com'})
print(f"Add to scope: {r.json()['message']}")

# Check if URL is in scope
test_url = 'https://www.mintmobile.com/wp-json/brazeapi/v1/users/track'
r = requests.get(f'{API_URL}/scope/check?url={quote(test_url, safe="")}')
result = r.json()
print(f"Check scope: {result['url'][:50]}... -> In scope: {result['in_scope']}")

# 2. SEND AUTHENTICATED REQUEST TO REPEATER
print("\n[2] SEND AUTHENTICATED REQUEST")
print("-" * 70)

COOKIES = "OPTIMIZELY_USER_ID=62f1-fa07-600e-4d3b; __cf_bm=A6T.fFJXyyXSN3Feu7Hpq1PUtj98vsFE_A6v83DrZ.s-1762812984.6268444-1.0.1.1-VVMFLvh_mMQ3rxUZRqe1d98wvYqYwHkYHlb8HsjCWEgf5EhEo4qjdTZoTZV8XTnvP44xdqSXRihLFdXw31Hl2g; cf_clearance=QLFRQyj5gqpHnoCAXAsEVeZy_MEFn0CsrTmPJjWbcFc-1762812943-1.2.1.1-AYZbTWPc8.kDFhb.ypuLlPT8DPoCQRJ_w1CtU5XYzCXvBTIsCo5_yv74lMt2JbgKj43H.wJtqr0E_kUdxSuOTjj1FzLsUoiqRhFT6WPTECcDYrqQr9KLbGk7Ip2w_XVIwrCkPL9hl7GHh6DLVGvbmtaRTK9YmqA5_qKz6v1sQqBMD.1Lk2GlJ7nJaQB3V0k4_VuwlxEI1lLO9A4qEEJo4sVYG0Vhv0z6I8Q.DcU"

body = '{"attributes":[{"external_id":"auto_test","email":"test@example.com"}]}'
request = f'POST /wp-json/brazeapi/v1/users/track HTTP/1.1\r\n'
request += f'Host: www.mintmobile.com\r\n'
request += f'User-Agent: Mozilla/5.0\r\n'
request += f'Accept: application/json\r\n'
request += f'Origin: https://evil-site.com\r\n'
request += f'Cookie: {COOKIES}\r\n'
request += f'Content-Type: application/json\r\n'
request += f'Content-Length: {len(body)}\r\n'
request += f'\r\n{body}'

request_b64 = base64.b64encode(request.encode()).decode()

r = requests.post(f'{API_URL}/repeater/send', json={
    'request': request_b64,
    'url': 'https://www.mintmobile.com/wp-json/brazeapi/v1/users/track'
})
print(f"Repeater: {r.json()['message']}")
print("   - Includes your real Cloudflare cookies")
print("   - Evil Origin header (CSRF test)")
print("   - Check Burp Repeater tab 'API Sent'")

# 3. SEND TO INTRUDER FOR FUZZING
print("\n[3] SEND TO INTRUDER")
print("-" * 70)

r = requests.post(f'{API_URL}/intruder/send', json={
    'request': request_b64,
    'url': 'https://www.mintmobile.com/wp-json/brazeapi/v1/users/track',
    'positions': [{'start': 5, 'end': 10}]
})
print(f"Intruder: {r.json()['message']}")
print("   - Check Burp Intruder tab")
print("   - Set attack positions manually")
print("   - Ready for fuzzing")

# 4. DECODER
print("\n[4] DECODER")
print("-" * 70)

# Encode payload
payload = '<script>alert(document.cookie)</script>'
r = requests.post(f'{API_URL}/decoder/encode', json={
    'data': payload,
    'encoding': 'base64'
})
encoded = r.json()['encoded']
print(f"Encoded XSS: {encoded}")

# Decode
r = requests.post(f'{API_URL}/decoder/decode', json={
    'data': encoded,
    'encoding': 'base64'
})
decoded = r.json()['decoded']
print(f"Decoded: {decoded}")

# 5. EXTENSIONS
print("\n[5] EXTENSIONS")
print("-" * 70)

r = requests.get(f'{API_URL}/extensions/list')
result = r.json()
print(f"Loaded extensions: {result['count']}")
print(f"Status: {result['message']}")

# 6. PROXY HISTORY
print("\n[6] PROXY HISTORY")
print("-" * 70)

r = requests.get(f'{API_URL}/proxy/history')
history = r.json()
print(f"Total logged requests: {len(history)}")

if history:
    print("Latest requests:")
    for item in history[-3:]:
        url = item['url']
        method = item['method']
        status = item.get('status', '?')
        print(f"   [{status}] {method:4s} {url[:55]}...")

# 7. TARGET SITEMAP
print("\n[7] TARGET SITEMAP")
print("-" * 70)

r = requests.get(f'{API_URL}/target/sitemap')
sitemap = r.json()
print(f"Total endpoints: {len(sitemap)}")

# Find mintmobile endpoints
mint_endpoints = [item for item in sitemap if 'mintmobile' in item.get('url', '').lower()]
if mint_endpoints:
    print(f"Mint Mobile endpoints: {len(mint_endpoints)}")
    print("Sample endpoints:")
    for item in mint_endpoints[:3]:
        print(f"   [{item['status']}] {item['method']:4s} {item['url'][:50]}...")

# SUMMARY
print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)

print("\nWhat I just did:")
print("  [+] Added www.mintmobile.com to scope")
print("  [+] Verified URL is in scope")
print("  [+] Sent authenticated CSRF test to Repeater")
print("  [+] Sent same request to Intruder for fuzzing")
print("  [+] Encoded/decoded XSS payload")
print("  [+] Listed loaded extensions")
print("  [+] Accessed proxy history")
print("  [+] Retrieved target sitemap")

print("\nWhat I can do for you:")
print("  1. Automatically scope targets")
print("  2. Send authenticated requests with your cookies")
print("  3. Set up fuzzing attacks")
print("  4. Encode/decode data on the fly")
print("  5. Analyze all HTTP traffic")
print("  6. Map entire attack surface")
print("  7. Manage Burp settings programmatically")

print("\n" + "=" * 70)
print("I HAVE FULL CONTROL OF YOUR BURP SUITE!")
print("=" * 70)
