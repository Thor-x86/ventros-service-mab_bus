from http.server import BaseHTTPRequestHandler, HTTPServer
import json


class ApiServer(BaseHTTPRequestHandler):
    def do_GET(self):
        # Prohibit sub-path
        if self.path != '/':
            self.send_response_only(404)
            return

        content = bytes(json.dumps(ApiServer.sharedMemory.copy()), 'utf-8')

        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', len(content))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers',
                         'Content-Type, Content-Length')
        self.end_headers()
        self.wfile.write(content)
        self.wfile.flush()

    def do_POST(self):
        # Prohibit sub-path
        if self.path != '/':
            self.send_response_only(404)
            return

        if self.headers.get_content_type() != 'application/json':
            self.send_response_only(415)
            return

        length = int(self.headers.get('content-length'))
        content = dict()
        try:
            content = json.loads(self.rfile.read(length))
        except json.JSONDecodeError:
            self.send_response_only(400)
            return

        if 'display' in content:
            ApiServer.sharedMemory['display'] = content['display']

        self.send_response(201)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers',
                         'Content-Type, Content-Length')
        self.end_headers()

    def do_OPTIONS(self):
        # Prohibit sub-path
        if self.path != '/':
            self.send_response_only(404)
            return

        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers',
                         'Content-Type, Content-Length')
        self.end_headers()


def handler(port: int, sharedMemory: dict):
    ApiServer.sharedMemory = sharedMemory
    apiServer = HTTPServer(('localhost', port), ApiServer)
    apiServer.serve_forever()
