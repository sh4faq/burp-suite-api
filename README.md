# Burp Suite Full Control API

Complete programmatic control of Burp Suite via REST API. Send authenticated requests, manage scope, control settings, and automate security testing.

## Features

- **Full Tool Access**: Repeater, Intruder, Decoder, Logger
- **Scope Management**: Add/remove URLs, check scope status
- **Settings Control**: Save/load state, proxy configuration
- **Extension Management**: List and interact with loaded extensions
- **Authenticated Testing**: Use your real session cookies in automated requests

## Quick Start

### 1. Load Extension in Burp Suite

1. Open Burp Suite
2. Go to **Extensions** → **Add**
3. Extension type: **Python**
4. Select: `burp_full_access.py`
5. Click **Next**

You should see:
```
[+] Burp Full Access Extension loaded!
[+] API: http://127.0.0.1:8888
[+] Available endpoints:
    === TOOLS ===
    POST /repeater/send
    POST /intruder/send
    ...
```

### 2. Test It

```bash
python demo_full_control.py
```

This will:
- Add target to scope
- Send authenticated request to Repeater
- Send request to Intruder for fuzzing
- Encode/decode data
- Access proxy history

## API Endpoints

### Tools

```bash
# Send to Repeater
POST /repeater/send
Body: {"request": "base64_request", "url": "https://target.com"}

# Send to Intruder
POST /intruder/send
Body: {"request": "base64_request", "url": "https://target.com", "positions": [{"start": 5, "end": 10}]}

# Decode/Encode
POST /decoder/decode
Body: {"data": "encoded_text", "encoding": "base64|url|html"}

POST /decoder/encode
Body: {"data": "plain_text", "encoding": "base64|url|html"}
```

### Scope Management

```bash
# Add to scope
POST /scope/add
Body: {"url": "https://target.com"}

# Remove from scope
POST /scope/remove
Body: {"url": "https://target.com"}

# Check if in scope
GET /scope/check?url=https://target.com

# Get current scope
GET /scope/get
```

### Settings

```bash
# Get Burp version
GET /settings/version

# Save Burp state
POST /settings/save
Body: {"filename": "C:/path/to/state.burp"}

# Load Burp state
POST /settings/load
Body: {"filename": "C:/path/to/state.burp"}

# Get proxy config
GET /settings/proxy
```

### History & Logging

```bash
# Get proxy history
GET /proxy/history

# Get target sitemap
GET /target/sitemap
```

### Extensions

```bash
# List loaded extensions
GET /extensions/list

# Get extension output
GET /extensions/output
```

## Python Usage Examples

```python
import requests
import base64

API_URL = "http://127.0.0.1:8888"

# 1. Add to scope
requests.post(f'{API_URL}/scope/add', json={
    'url': 'https://www.example.com'
})

# 2. Send authenticated request to Repeater
cookies = "session=abc123; token=xyz789"
body = '{"user": "test"}'
request = f'''POST /api/endpoint HTTP/1.1\r
Host: www.example.com\r
Cookie: {cookies}\r
Content-Type: application/json\r
Content-Length: {len(body)}\r
\r
{body}'''

request_b64 = base64.b64encode(request.encode()).decode()

requests.post(f'{API_URL}/repeater/send', json={
    'request': request_b64,
    'url': 'https://www.example.com/api/endpoint'
})

# 3. Encode payload
r = requests.post(f'{API_URL}/decoder/encode', json={
    'data': '<script>alert(1)</script>',
    'encoding': 'base64'
})
print(r.json()['encoded'])

# 4. Get proxy history
r = requests.get(f'{API_URL}/proxy/history')
history = r.json()
print(f"Total requests: {len(history)}")
```

## Files

- **burp_full_access.py** - Main Burp extension (load this in Burp)
- **demo_full_control.py** - Demo/test script showing all features
- **API_DOCUMENTATION.md** - Complete API reference

## Requirements

- Burp Suite (Free or Pro)
- Jython (bundled with Burp)
- Python 3.x (for client scripts)
- requests library: `pip install requests`

## Notes

- Extension runs on port **8888** by default
- All HTTP requests must use proper CRLF line endings (`\r\n`)
- Base64 encode requests when sending to Repeater/Intruder
- Free edition has rate limiting on Intruder

## Troubleshooting

**Port already in use error:**
```
[-] Server error: [Errno 100] Address already in use
```
Solution: Unload old extension first (Extensions → Installed → Uncheck)

**Extension won't load:**
- Check Burp Output tab for errors
- Make sure file uses Python 2 syntax (no f-strings)
- Try restarting Burp Suite

**API not responding:**
```bash
curl http://127.0.0.1:8888/health
```
Should return `{"status": "ok", ...}`

## What's Removed

These features are NOT included (as they're not essential or require Pro):
- Collaborator (requires setup)
- Active Scanner (requires Burp Pro)
- Sequencer (rarely used)

## License

MIT

## Author

Created for automated security testing and Burp Suite workflow automation.
