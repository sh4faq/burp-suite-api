# Burp Suite Full Control API Documentation

## Base URL
```
http://127.0.0.1:8888
```

## Available Endpoints

### TOOLS

#### Repeater
```
POST /repeater/send
Body: {"request": "base64_encoded_request", "url": "https://target.com"}
Response: {"success": true, "message": "Sent to Repeater"}
```

#### Intruder
```
POST /intruder/send
Body: {"request": "base64_request", "url": "https://target.com", "positions": [{"start": 5, "end": 10}]}
Response: {"success": true, "message": "Sent to Intruder"}
```

#### Decoder
```
POST /decoder/encode
Body: {"data": "text", "encoding": "base64|url|html"}
Response: {"success": true, "encoded": "result"}

POST /decoder/decode
Body: {"data": "encoded_text", "encoding": "base64|url|html"}
Response: {"success": true, "decoded": "result"}
```

### SCOPE MANAGEMENT

#### Get Scope
```
GET /scope/get
Response: {"success": true, "scope": [], "message": "..."}
```

#### Add to Scope
```
POST /scope/add
Body: {"url": "https://www.mintmobile.com"}
Response: {"success": true, "message": "Added to scope: ..."}
```

#### Remove from Scope
```
POST /scope/remove
Body: {"url": "https://www.mintmobile.com"}
Response: {"success": true, "message": "Removed from scope: ..."}
```

#### Check if in Scope
```
GET /scope/check?url=https://www.mintmobile.com
Response: {"success": true, "url": "...", "in_scope": true}
```

### SETTINGS

#### Get Burp Version
```
GET /settings/version
Response: {"success": true, "version": ["Burp Suite ...", "..."]}
```

#### Save Burp State
```
POST /settings/save
Body: {"filename": "C:/path/to/burp_state.burp"}
Response: {"success": true, "message": "State saved to ..."}
```

#### Load Burp State
```
POST /settings/load
Body: {"filename": "C:/path/to/burp_state.burp"}
Response: {"success": true, "message": "State loaded from ..."}
```

#### Get Proxy Config
```
GET /settings/proxy
Response: {"success": true, "message": "Proxy configuration available in Burp settings"}
```

#### Exit Burp Suite
```
POST /settings/exit
Response: {"success": true, "message": "Burp Suite shutting down"}
```

### EXTENSIONS

#### List Extensions
```
GET /extensions/list
Response: {"success": true, "count": 0, "extensions": [], "message": "..."}
```

#### Get Extension Output
```
GET /extensions/output
Response: {"success": true, "message": "Check Burp Output tab for extension logs"}
```

### LOGGING & HISTORY

#### Proxy History
```
GET /proxy/history
Response: [{"url": "...", "method": "GET", "status": 200, "request": "base64", "response": "base64", "timestamp": "..."}]
```

#### Target Sitemap
```
GET /target/sitemap
Response: [{"url": "...", "method": "GET", "status": 200, "length": 1234}]
```

### HEALTH CHECK

```
GET /health
GET /
Response: {
  "status": "ok",
  "tools_available": ["Repeater", "Intruder", "Decoder", "Logger", "Extensions", "Scope", "Settings"],
  "endpoints": [...]
}
```

## Usage Examples

### Python

```python
import requests
import base64

API_URL = "http://127.0.0.1:8888"

# Send to Repeater
request = "GET / HTTP/1.1\r\nHost: example.com\r\n\r\n"
request_b64 = base64.b64encode(request.encode()).decode()

r = requests.post(f'{API_URL}/repeater/send', json={
    'request': request_b64,
    'url': 'https://example.com'
})
print(r.json())

# Add to scope
r = requests.post(f'{API_URL}/scope/add', json={
    'url': 'https://www.mintmobile.com'
})
print(r.json())

# Decode base64
r = requests.post(f'{API_URL}/decoder/decode', json={
    'data': 'SGVsbG8gV29ybGQ=',
    'encoding': 'base64'
})
print(r.json())

# Get Burp version
r = requests.get(f'{API_URL}/settings/version')
print(r.json())

# Get proxy history
r = requests.get(f'{API_URL}/proxy/history')
history = r.json()
print(f"Total requests: {len(history)}")
```

## Features

### What You Can Do:

1. **Automated Testing**
   - Send authenticated requests to Repeater
   - Set up Intruder attacks programmatically
   - Decode/encode data on the fly

2. **Scope Management**
   - Automatically add discovered endpoints to scope
   - Remove out-of-scope targets
   - Check if URLs are in scope before testing

3. **State Management**
   - Save Burp state for different projects
   - Load previous states to resume work
   - Export/import configurations

4. **Extension Management**
   - List all loaded extensions
   - View extension output logs
   - Integrate with other Burp extensions

5. **Traffic Analysis**
   - Access full proxy history
   - Get complete sitemap
   - Analyze requests/responses programmatically

### Removed Features (Not Available in Free):
- ❌ Collaborator (requires setup)
- ❌ Scanner (requires Pro)

## Notes

- All requests must be properly formatted HTTP
- Use `\r\n` for line endings in HTTP requests
- Base64 encode binary data
- Check `/health` endpoint to verify API is running
- Extension must be loaded in Burp for API to work

## Reload Extension

After updating the extension file:
1. Burp > Extensions > Installed
2. Uncheck the extension
3. Check it again to reload

Or:
1. Remove the extension
2. Add > Python > Select burp_full_access.py
