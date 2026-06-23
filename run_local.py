import http.server
import socketserver
import os
import json
from urllib.parse import urlparse, parse_qs
from api.gsc import generate_fake_seo_data, fetch_real_seo_data
from api.pagespeed import fetch_live_pagespeed
from api.scraper import run_seo_scrape
from api.ai_agents import run_agent_alpha, run_agent_beta
from api.ai_agents import run_agent_alpha, run_agent_beta, run_agent_gamma_preview, run_agent_gamma_commit
import os
import socketserver

# Railway injects a PORT env var. If it's missing, default back to 8000 for local testing.
PORT = int(os.environ.get("PORT", 8000))

class UnifiedDashboardHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)

        # Route 1: Search Console API (Supports Live & Mock toggling + Competitor Detection)
        if parsed_path.path == '/api/gsc':
            query_components = parse_qs(parsed_path.query)

            # Extract both the mode and the target URL from the incoming request
            mode = query_components.get("mode", ["presentation"])[0]
            target_url = query_components.get("url", [""])[0] # <-- THIS IS WHAT WAS MISSING!

            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()

            if mode == "live":
                response_data = fetch_real_seo_data()
            else:
                # Pass the target_url into the fake data engine so it can spot "github.com"
                response_data = generate_fake_seo_data(target_url)

            self.wfile.write(json.dumps(response_data).encode('utf-8'))
            return

        # Route 2: Live PageSpeed API
        elif parsed_path.path == '/api/pagespeed':
            query_components = parse_qs(parsed_path.query)
            target_url = query_components.get("url", [""])[0]

            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()

            if not target_url:
                response_data = {"status": "ERROR", "message": "No URL provided."}
            else:
                response_data = fetch_live_pagespeed(target_url)

            self.wfile.write(json.dumps(response_data).encode('utf-8'))
            return

        # Route 3: Serve frontend assets
        elif parsed_path.path == '/api/advanced-scrape':
            query_components = parse_qs(parsed_path.query)
            target_url = query_components.get("url", [""])[0]

            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()

            if not target_url:
                response_data = {"status": "ERROR", "message": "No URL provided."}
            else:
                response_data = run_seo_scrape(target_url)

            self.wfile.write(json.dumps(response_data).encode('utf-8'))
            return

        # Route 4: Agent Alpha (Website SEO)
        elif parsed_path.path == '/api/ai-alpha':
            query_components = parse_qs(parsed_path.query)
            target_url = query_components.get("url", ["https://verisimilitude.uk"])[0]
            use_mock = query_components.get("mock", ["true"])[0].lower() == "true"

            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()

            response_data = run_agent_alpha(target_url, use_mock)
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
            return

        # Route 5: Agent Beta (Repo SEO)
        elif parsed_path.path == '/api/ai-beta':
            query_components = parse_qs(parsed_path.query)
            repo_url = query_components.get("url", [""])[0]

            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()

            if not repo_url:
                self.wfile.write(json.dumps({"status": "ERROR", "message": "Repo URL required"}).encode('utf-8'))
                return

            response_data = run_agent_beta(repo_url)
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
            return

        # Route 6: Agent Gamma (Auto-PR & Memory)
        # Route 6A: Agent Gamma (Preview)
        elif parsed_path.path == '/api/ai-gamma-preview':
            query_components = parse_qs(parsed_path.query)
            repo_url = query_components.get("url", [""])[0]

            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()

            response_data = run_agent_gamma_preview(repo_url)
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
            return

        # Route 6B: Agent Gamma (Commit/PR)
        elif parsed_path.path == '/api/ai-gamma-commit':
            query_components = parse_qs(parsed_path.query)
            repo_url = query_components.get("url", [""])[0]

            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()

            response_data = run_agent_gamma_commit(repo_url)
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
            return

        # Route 7: Fetch Memory Logs for the UI
        elif parsed_path.path == '/api/memory':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()

            try:
                with open('memory.json', 'r') as f:
                    memory_data = json.load(f)
            except:
                memory_data = []

            self.wfile.write(json.dumps(memory_data).encode('utf-8'))
            return

        # Route 8: Serve frontend assets
        if self.path == '/' or self.path == '/index.html':
            self.path = '/public/index.html'
        elif not self.path.startswith('/public/'):
            self.path = f'/public{self.path}'

        return super().do_GET()

def do_POST(self):
    parsed_path = urlparse(self.path)
    # -------------------------------------------------------------------
    # ANNA INTEGRATION: Executa JSON-RPC 2.0 Endpoint Over HTTP (Failsafe)
    # -------------------------------------------------------------------
    if parsed_path.path == '/executa':
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        try:
            request_payload = json.loads(post_data)
            response_payload = execute_anna_rpc(request_payload)

            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(response_payload).encode('utf-8'))
        except Exception as e:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(json.dumps({"jsonrpc": "2.0", "error": {"code": -32700, "message": str(e)}, "id": None}).encode('utf-8'))
        return

    self.send_response(404)
    self.end_headers()

# -------------------------------------------------------------------
# CORE ANNA EXECUTA PROTOCOL ROUTER (Handles both stdio & web endpoints)
# -------------------------------------------------------------------
def execute_anna_rpc(request_payload):
    method = request_payload.get("method")
    params = request_payload.get("params", {})
    req_id = request_payload.get("id")

    # 1. Anna Discovery Contract (Handles both 'describe' and your custom 'discovery' fallback)
    if method in ["describe", "discovery"]:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "name": "DASHA-autoSEO",
                "description": "Autonomous AI SEO auditing and automated GitHub PR generator",
                "tools": [
                    {
                        "name": "fetch_gsc_data",
                        "description": "Fetches Search Console analytics data or mock performance data for a target URL.",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "url": {"type": "string", "description": "The target website URL"},
                                "mode": {"type": "string", "description": "Connection mode ('live' or 'presentation')"}
                            },
                            "required": ["url"]
                        }
                    },
                    {
                        "name": "fetch_pagespeed_data",
                        "description": "Performs a live technical PageSpeed audit for web performance metrics.",
                        "parameters": {
                            "type": "object",
                            "properties": {"url": {"type": "string", "description": "The website URL to test"}},
                            "required": ["url"]
                        }
                    },
                    {
                        "name": "generate_auto_pr",
                        "description": "Triggers Agent Gamma to rewrite semantic content and submit an automated GitHub Pull Request.",
                        "parameters": {
                            "type": "object",
                            "properties": {"url": {"type": "string", "description": "The GitHub repository URL"}},
                            "required": ["url"]
                        }
                    }
                ]
            }
        }

    # 2. Anna Execution Contract (Unwraps Anna's standard 'invoke' method structure)
    actual_method = params.get("method") if method == "invoke" else method
    actual_params = params.get("params") if method == "invoke" else params
    if not actual_params:
        actual_params = params

    try:
        if actual_method == "fetch_gsc_data":
            target_url = actual_params.get("url", "")
            mode = actual_params.get("mode", "presentation")
            result = fetch_real_seo_data() if mode == "live" else generate_fake_seo_data(target_url)
            return {"jsonrpc": "2.0", "result": result, "id": req_id}

        elif actual_method == "fetch_pagespeed_data":
            target_url = actual_params.get("url", "")
            if not target_url:
                return {"jsonrpc": "2.0", "error": {"code": -32602, "message": "Missing URL parameter"}, "id": req_id}
            result = fetch_live_pagespeed(target_url)
            return {"jsonrpc": "2.0", "result": result, "id": req_id}

        elif actual_method == "generate_auto_pr":
            repo_url = actual_params.get("url", "")
            if not repo_url:
                return {"jsonrpc": "2.0", "error": {"code": -32602, "message": "Missing repository URL"}, "id": req_id}
            # Pre-warm cache step for Agent Gamma pipeline compatibility
            run_agent_gamma_preview(repo_url)
            result = run_agent_gamma_commit(repo_url)
            return {"jsonrpc": "2.0", "result": result, "id": req_id}

        else:
            return {"jsonrpc": "2.0", "error": {"code": -32601, "message": f"Method '{actual_method}' not found."}, "id": req_id}
    except Exception as e:
        return {"jsonrpc": "2.0", "error": {"code": -32603, "message": str(e)}, "id": req_id}

# -------------------------------------------------------------------
# STDIO THREAD FOR NATIVE ANNA EXECUTIVE ENVIRONMENT
# -------------------------------------------------------------------
def stdio_background_listener():
    import sys
    import threading
    def listen():
        for line in sys.stdin:
            if not line.strip(): continue
            try:
                payload = json.loads(line)
                response = execute_anna_rpc(payload)
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()
            except Exception:
                pass
    t = threading.Thread(target=listen, daemon=True)
    t.start()

# Server Boot Initialization
if __name__ == "__main__":
    import threading
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print(f"  Threaded SEO Dashboard local engine initializing on port {PORT}...")

    # Spin up native background bridge for Anna's stream architecture (still works locally)
    stdio_background_listener()

    # Update the host to "0.0.0.0" to accept external cloud traffic
    with socketserver.ThreadingTCPServer(("0.0.0.0", PORT), UnifiedDashboardHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nStopping dashboard server.")
            httpd.server_close()

os.chdir(os.path.dirname(os.path.abspath(__file__)))
print("🚀 Threaded SEO Dashboard local engine initializing...")
print(f"🔗 Click here to view your dashboard: http://localhost:{PORT}")

with socketserver.ThreadingTCPServer(("", PORT), UnifiedDashboardHandler) as httpd:
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping local dashboard server.")
        httpd.server_close()