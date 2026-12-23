# Burp Suite API

A Burp Suite extension that runs a small REST API on your own machine, so a script or an AI agent can read the proxy history, send requests to Repeater and Intruder, and manage scope.

![A script or an AI agent sends plain HTTP requests to the extension, and the extension uses the parts of Burp Suite](docs/how-it-works.svg)

## Features

- **Tools**: send requests to Repeater and Intruder, encode and decode (base64 and URL)
- **Traffic**: read the last 100 proxy requests since the extension loaded, and the first 100 sitemap entries
- **Scope**: add, remove and check URLs
- **Settings**: Burp version
- **Burp Pro only**: scanner issues and Collaborator payloads
- **Authenticated testing**: use your own session cookies in the requests you send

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
- Send a request with a session cookie to Repeater
- Send the same request to Intruder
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
Body: {"request": "base64_request", "url": "https://target.com"}

# Decode/Encode
POST /decoder/decode
Body: {"data": "encoded_text", "encoding": "base64|url"}

POST /decoder/encode
Body: {"data": "plain_text", "encoding": "base64|url"}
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
```

### Settings

```bash
# Get Burp version
GET /settings/version

# Close Burp
POST /settings/exit
Body: {}
```

### History & Logging

```bash
# Get proxy history
GET /proxy/history

# Get target sitemap
GET /target/sitemap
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
- **demo_full_control.py** - Demo script for the main features
- **API_DOCUMENTATION.md** - Complete API reference

## Requirements

- Burp Suite (Free or Pro)
- Jython standalone JAR ([download](https://www.jython.org/download)), set in Burp under Extensions settings, Python environment
- Python 3.x (for client scripts)
- requests library: `pip install requests`

## Notes

- Extension runs on port **8888**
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

## Security

There is no login. The API only listens on 127.0.0.1 and refuses requests that come from a web page, but any program running on your computer can use it while the extension is loaded. Unload it when you are done.

## Not finished

These endpoints exist but only answer with a short message for now: `/scanner/scan`, `/scope/get`, `/settings/proxy`, `/extensions/list` and `/extensions/output`. `/settings/save` and `/settings/load` don't work, because Burp replaced state files with project files. HTML encoding and reading Collaborator results don't work yet either. Set the attack positions in the Intruder tab, the API doesn't set them. Sequencer is not covered.

## License

MIT

## Author

Created for automated security testing and Burp Suite workflow automation.
