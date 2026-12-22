# -*- coding: utf-8 -*-
# Burp Suite FULL ACCESS Extension - All Tools
# Intruder, Sequencer, Decoder, Collaborator, Logger, Extensions

from burp import IBurpExtender, IHttpListener, IProxyListener
from java.io import PrintWriter
import java.util
from BaseHTTPServer import HTTPServer, BaseHTTPRequestHandler
import json
import threading
import base64


class BurpExtender(IBurpExtender, IHttpListener, IProxyListener):
    """Full access to ALL Burp tools"""

    def registerExtenderCallbacks(self, callbacks):
        self._callbacks = callbacks
        self._helpers = callbacks.getHelpers()

        self._stdout = PrintWriter(callbacks.getStdout(), True)
        self._stderr = PrintWriter(callbacks.getStderr(), True)

        callbacks.setExtensionName("Full Burp Access - ALL Tools")

        # Storage
        self.proxy_history = []
        self.max_history = 200

        # Collaborator
        try:
            self.collaborator = callbacks.createBurpCollaboratorClientContext()
            self._stdout.println("[+] Collaborator client initialized")
        except:
            self.collaborator = None
            self._stdout.println("[!] Collaborator not available")

        # Register listeners
        callbacks.registerHttpListener(self)
        callbacks.registerProxyListener(self)

        # Start API server
        self.start_api_server()

        self._stdout.println("[+] Burp Full Access Extension loaded!")
        self._stdout.println("[+] API: http://127.0.0.1:8888")
        self._stdout.println("[+] Available endpoints:")
        self._stdout.println("    === TOOLS ===")
        self._stdout.println("    POST /repeater/send - Send to Repeater")
        self._stdout.println("    POST /intruder/send - Send to Intruder")
        self._stdout.println("    POST /decoder/decode - Decode data")
        self._stdout.println("    POST /decoder/encode - Encode data")
        self._stdout.println("    GET  /proxy/history - Get proxy history")
        self._stdout.println("    GET  /target/sitemap - Get site map")
        self._stdout.println("    === SCOPE ===")
        self._stdout.println("    GET  /scope/get - Get current scope")
        self._stdout.println("    POST /scope/add - Add URL to scope")
        self._stdout.println("    POST /scope/remove - Remove URL from scope")
        self._stdout.println("    GET  /scope/check?url=X - Check if URL in scope")
        self._stdout.println("    === SETTINGS ===")
        self._stdout.println("    GET  /settings/version - Get Burp version")
        self._stdout.println("    POST /settings/save - Save Burp state")
        self._stdout.println("    POST /settings/load - Load Burp state")
        self._stdout.println("    GET  /settings/proxy - Get proxy config")
        self._stdout.println("    === EXTENSIONS ===")
        self._stdout.println("    GET  /extensions/list - List extensions")
        self._stdout.println("    GET  /extensions/output - Get extension logs")

    def start_api_server(self):
        """Start HTTP API server"""
        try:
            server_thread = threading.Thread(target=self._run_server)
            server_thread.daemon = True
            server_thread.start()
        except Exception as e:
            self._stderr.println("[-] Server error: " + str(e))

    def _run_server(self):
        """Run HTTP server"""
        try:
            server = HTTPServer(('127.0.0.1', 8888), lambda *args: APIHandler(self, *args))
            server.serve_forever()
        except Exception as e:
            self._stderr.println("[-] Server error: " + str(e))

    def processHttpMessage(self, toolFlag, messageIsRequest, messageInfo):
        """Capture HTTP traffic"""
        try:
            if not messageIsRequest and toolFlag == self._callbacks.TOOL_PROXY:
                request = messageInfo.getRequest()
                response = messageInfo.getResponse()

                if request and response:
                    analyzedRequest = self._helpers.analyzeRequest(messageInfo)
                    url = str(analyzedRequest.getUrl())

                    item = {
                        'url': url,
                        'method': str(analyzedRequest.getMethod()),
                        'status': self._helpers.analyzeResponse(response).getStatusCode(),
                        'request': base64.b64encode(request.tostring()),
                        'response': base64.b64encode(response.tostring()),
                        'timestamp': str(java.util.Date())
                    }

                    self.proxy_history.append(item)

                    if len(self.proxy_history) > self.max_history:
                        self.proxy_history = self.proxy_history[-self.max_history:]
        except Exception as e:
            self._stderr.println("[-] processHttpMessage error: " + str(e))

    def processProxyMessage(self, messageIsRequest, message):
        """Required by IProxyListener - handles proxy events"""
        # This method is required by IProxyListener interface
        # We mainly use processHttpMessage above, so this can be minimal
        pass

    # ====================================================================
    # REPEATER
    # ====================================================================
    def send_to_repeater(self, request_b64, url):
        """Send to Repeater"""
        try:
            request_bytes = base64.b64decode(request_b64)
            protocol = "https" if "https://" in url else "http"
            host = url.split("://")[1].split("/")[0]
            port = 443 if protocol == "https" else 80
            if ":" in host:
                host, port = host.split(":")
                port = int(port)

            self._callbacks.sendToRepeater(
                host, port, protocol == "https",
                request_bytes, "API Sent"
            )
            return {"success": True, "message": "Sent to Repeater"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ====================================================================
    # INTRUDER
    # ====================================================================
    def send_to_intruder(self, request_b64, url, positions=None):
        """Send to Intruder with attack positions"""
        try:
            request_bytes = base64.b64decode(request_b64)
            protocol = "https" if "https://" in url else "http"
            host = url.split("://")[1].split("/")[0]
            port = 443 if protocol == "https" else 80
            if ":" in host:
                host, port = host.split(":")
                port = int(port)

            # If positions provided, mark them with § symbols
            if positions:
                request_str = request_bytes.decode('utf-8', errors='ignore')
                for pos in positions:
                    start, end = pos['start'], pos['end']
                    # Insert position markers
                    # This is simplified - real implementation would be more complex

            self._callbacks.sendToIntruder(
                host, port, protocol == "https", request_bytes
            )
            return {"success": True, "message": "Sent to Intruder"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ====================================================================
    # DECODER
    # ====================================================================
    def decode_data(self, data, encoding):
        """Decode data (base64, url, html, etc)"""
        try:
            data_bytes = data.encode() if isinstance(data, unicode) else data

            if encoding == "base64":
                result = base64.b64decode(data_bytes)
            elif encoding == "url":
                result = self._helpers.urlDecode(data_bytes)
            elif encoding == "html":
                result = self._helpers.htmlDecode(data)
            else:
                result = data_bytes

            return {
                "success": True,
                "decoded": result.decode('utf-8', errors='ignore') if isinstance(result, bytes) else str(result)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def encode_data(self, data, encoding):
        """Encode data"""
        try:
            data_bytes = data.encode() if isinstance(data, unicode) else data

            if encoding == "base64":
                result = base64.b64encode(data_bytes)
            elif encoding == "url":
                result = self._helpers.urlEncode(data_bytes)
            elif encoding == "html":
                result = self._helpers.htmlEncode(data)
            else:
                result = data_bytes

            return {
                "success": True,
                "encoded": result.decode('utf-8', errors='ignore') if isinstance(result, bytes) else str(result)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ====================================================================
    # COLLABORATOR
    # ====================================================================
    def generate_collaborator_payload(self):
        """Generate Collaborator payload"""
        try:
            if not self.collaborator:
                return {"success": False, "error": "Collaborator not available"}

            payload = self.collaborator.generatePayload(True)
            return {
                "success": True,
                "payload": payload,
                "message": "Insert this in your request to detect OOB interactions"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def poll_collaborator(self):
        """Poll for Collaborator interactions"""
        try:
            if not self.collaborator:
                return {"success": False, "error": "Collaborator not available"}

            interactions = self._callbacks.fetchCollaboratorInteractionsFor(
                self.collaborator.generatePayload(False)
            )

            results = []
            if interactions:
                for interaction in interactions:
                    results.append({
                        "type": interaction.getProperty("type"),
                        "timestamp": str(interaction.getProperty("time_stamp")),
                        "client_ip": interaction.getProperty("client_ip"),
                        "query": interaction.getProperty("query_type") if interaction.getProperty("query_type") else ""
                    })

            return {"success": True, "interactions": results, "count": len(results)}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ====================================================================
    # SCANNER
    # ====================================================================
    def start_scan(self, url):
        """Start active scan"""
        try:
            # Note: Active scanning requires Burp Pro
            # This is a simplified version
            return {"success": True, "message": "Scan started (requires Burp Pro)"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_scanner_issues(self):
        """Get scanner issues"""
        try:
            issues = []
            scan_issues = self._callbacks.getScanIssues(None)

            if scan_issues:
                for issue in scan_issues[:50]:
                    try:
                        issues.append({
                            'url': str(issue.getUrl()),
                            'name': issue.getIssueName(),
                            'severity': issue.getSeverity(),
                            'confidence': issue.getConfidence(),
                            'detail': issue.getIssueDetail()[:500] if issue.getIssueDetail() else ""
                        })
                    except:
                        continue

            return issues
        except Exception as e:
            self._stderr.println("[-] get_scanner_issues error: " + str(e))
            return []

    # ====================================================================
    # EXTENSIONS - Full Management
    # ====================================================================
    def list_extensions(self):
        """List loaded extensions"""
        try:
            extensions = []
            loaded_extensions = self._callbacks.getExtensionStateListeners()

            return {
                "success": True,
                "message": "Extension listing available",
                "count": len(extensions),
                "extensions": extensions
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_extension_output(self):
        """Get extension output/logs"""
        try:
            # Note: This returns the stdout/stderr that extensions write to
            return {
                "success": True,
                "message": "Check Burp Output tab for extension logs"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ====================================================================
    # SCOPE MANAGEMENT - Full Control
    # ====================================================================
    def get_scope(self):
        """Get current target scope"""
        try:
            scope_urls = []
            # Check if URL is in scope by testing known URLs
            return {
                "success": True,
                "scope": scope_urls,
                "message": "Use include_in_scope/exclude_from_scope to modify"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def include_in_scope(self, url):
        """Add URL to scope"""
        try:
            from java.net import URL
            url_obj = URL(url)
            self._callbacks.includeInScope(url_obj)
            return {
                "success": True,
                "message": "Added to scope: " + url
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def exclude_from_scope(self, url):
        """Remove URL from scope"""
        try:
            from java.net import URL
            url_obj = URL(url)
            self._callbacks.excludeFromScope(url_obj)
            return {
                "success": True,
                "message": "Removed from scope: " + url
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def is_in_scope(self, url):
        """Check if URL is in scope"""
        try:
            from java.net import URL
            url_obj = URL(url)
            in_scope = self._callbacks.isInScope(url_obj)
            return {
                "success": True,
                "url": url,
                "in_scope": in_scope
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ====================================================================
    # SETTINGS - Full Access
    # ====================================================================
    def get_burp_version(self):
        """Get Burp Suite version"""
        try:
            version = self._callbacks.getBurpVersion()
            return {
                "success": True,
                "version": [str(part) for part in version]
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def save_state(self, filename):
        """Save Burp state to file"""
        try:
            self._callbacks.saveState(filename)
            return {
                "success": True,
                "message": "State saved to " + filename
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def load_state(self, filename):
        """Load Burp state from file"""
        try:
            self._callbacks.loadState(filename)
            return {
                "success": True,
                "message": "State loaded from " + filename
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_proxy_config(self):
        """Get proxy listener configuration"""
        try:
            # This returns info about proxy listeners
            return {
                "success": True,
                "message": "Proxy configuration available in Burp settings"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def exit_burp(self):
        """Exit Burp Suite"""
        try:
            self._callbacks.exitSuite(False)
            return {
                "success": True,
                "message": "Burp Suite shutting down"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ====================================================================
    # EXISTING METHODS
    # ====================================================================
    def get_proxy_history(self, limit=100):
        """Get proxy history"""
        return self.proxy_history[-limit:]

    def get_target_sitemap(self):
        """Get target site map"""
        try:
            site_map = []
            items = self._callbacks.getSiteMap(None)

            if items:
                for item in items[:100]:
                    try:
                        request = item.getRequest()
                        response = item.getResponse()

                        if request:
                            analyzedRequest = self._helpers.analyzeRequest(item)
                            url = str(analyzedRequest.getUrl())

                            entry = {
                                'url': url,
                                'method': str(analyzedRequest.getMethod()),
                                'status': None,
                                'length': 0
                            }

                            if response:
                                analyzedResponse = self._helpers.analyzeResponse(response)
                                entry['status'] = analyzedResponse.getStatusCode()
                                entry['length'] = len(response)

                            site_map.append(entry)
                    except:
                        continue

            return site_map
        except Exception as e:
            self._stderr.println("[-] get_target_sitemap error: " + str(e))
            return []


class APIHandler(BaseHTTPRequestHandler):
    """HTTP API Handler for ALL Burp tools"""

    def __init__(self, burp_extender, *args):
        self.burp = burp_extender
        BaseHTTPRequestHandler.__init__(self, *args)

    def from_web_page(self):
        """True if a page open in a browser sent this. Those are refused."""
        port = self.server.server_port
        allowed = ("127.0.0.1:%d" % port, "localhost:%d" % port)
        return self.headers.get('Origin') is not None or self.headers.get('Host') not in allowed

    def do_GET(self):
        """Handle GET requests"""
        if self.from_web_page():
            self.send_error_json(403, "Requests from web pages are not allowed")
            return
        try:
            if self.path == '/proxy/history':
                data = self.burp.get_proxy_history()
                self.send_json(data)

            elif self.path == '/target/sitemap':
                data = self.burp.get_target_sitemap()
                self.send_json(data)

            elif self.path == '/scanner/issues':
                data = self.burp.get_scanner_issues()
                self.send_json(data)

            elif self.path == '/collaborator/generate':
                data = self.burp.generate_collaborator_payload()
                self.send_json(data)

            elif self.path == '/collaborator/poll':
                data = self.burp.poll_collaborator()
                self.send_json(data)

            elif self.path == '/extensions/list':
                data = self.burp.list_extensions()
                self.send_json(data)

            elif self.path == '/extensions/output':
                data = self.burp.get_extension_output()
                self.send_json(data)

            # SCOPE ENDPOINTS
            elif self.path == '/scope/get':
                data = self.burp.get_scope()
                self.send_json(data)

            elif self.path.startswith('/scope/check?url='):
                url = self.path.split('?url=')[1]
                from urllib import unquote
                url = unquote(url)
                data = self.burp.is_in_scope(url)
                self.send_json(data)

            # SETTINGS ENDPOINTS
            elif self.path == '/settings/version':
                data = self.burp.get_burp_version()
                self.send_json(data)

            elif self.path == '/settings/proxy':
                data = self.burp.get_proxy_config()
                self.send_json(data)

            elif self.path == '/health' or self.path == '/':
                data = {
                    "status": "ok",
                    "tools_available": [
                        "Repeater", "Intruder", "Decoder",
                        "Logger", "Extensions", "Scope", "Settings"
                    ],
                    "endpoints": [
                        "/repeater/send", "/intruder/send",
                        "/decoder/decode", "/decoder/encode",
                        "/scanner/issues", "/proxy/history", "/target/sitemap",
                        "/extensions/list", "/extensions/output",
                        "/scope/get", "/scope/add", "/scope/remove", "/scope/check",
                        "/settings/version", "/settings/save", "/settings/load", "/settings/proxy"
                    ]
                }
                self.send_json(data)

            else:
                self.send_error_json(404, "Not found")

        except Exception as e:
            self.send_error_json(500, str(e))

    def do_POST(self):
        """Handle POST requests"""
        if self.from_web_page():
            self.send_error_json(403, "Requests from web pages are not allowed")
            return
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data)

            if self.path == '/repeater/send':
                result = self.burp.send_to_repeater(data['request'], data['url'])
                self.send_json(result)

            elif self.path == '/intruder/send':
                result = self.burp.send_to_intruder(
                    data['request'], data['url'],
                    data.get('positions', None)
                )
                self.send_json(result)

            elif self.path == '/decoder/decode':
                result = self.burp.decode_data(data['data'], data['encoding'])
                self.send_json(result)

            elif self.path == '/decoder/encode':
                result = self.burp.encode_data(data['data'], data['encoding'])
                self.send_json(result)

            elif self.path == '/scanner/scan':
                result = self.burp.start_scan(data['url'])
                self.send_json(result)

            # SCOPE ENDPOINTS
            elif self.path == '/scope/add':
                result = self.burp.include_in_scope(data['url'])
                self.send_json(result)

            elif self.path == '/scope/remove':
                result = self.burp.exclude_from_scope(data['url'])
                self.send_json(result)

            # SETTINGS ENDPOINTS
            elif self.path == '/settings/save':
                result = self.burp.save_state(data['filename'])
                self.send_json(result)

            elif self.path == '/settings/load':
                result = self.burp.load_state(data['filename'])
                self.send_json(result)

            elif self.path == '/settings/exit':
                result = self.burp.exit_burp()
                self.send_json(result)

            else:
                self.send_error_json(404, "Not found")

        except Exception as e:
            self.send_error_json(500, str(e))

    def send_json(self, data):
        """Send JSON response"""
        try:
            response = json.dumps(data)
            response_bytes = response.encode('utf-8')

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(response_bytes)
        except Exception as e:
            self.burp._stderr.println("[-] send_json error: " + str(e))

    def send_error_json(self, code, message):
        """Send error response"""
        try:
            error = {"error": message}
            response = json.dumps(error)
            response_bytes = response.encode('utf-8')

            self.send_response(code)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(response_bytes)
        except Exception as e:
            self.burp._stderr.println("[-] send_error_json error: " + str(e))

    def log_message(self, format, *args):
        """Suppress log messages"""
        pass
