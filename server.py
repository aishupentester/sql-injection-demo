from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import sqlite3

class LoginHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        parsed_path = urlparse(self.path)

        if parsed_path.path == "/" or parsed_path.path == "/login.html":
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            with open("login.html", "rb") as f:
                self.wfile.write(f.read())
            return

        if parsed_path.path == "/login":
            params = parse_qs(parsed_path.query)
            username = params.get("username", [""])[0]
            password = params.get("password", [""])[0]

            conn = sqlite3.connect("users.db")
            cursor = conn.cursor()

            # FIXED: using parameterized query instead of gluing strings
            query = "SELECT * FROM users WHERE username = ? AND password = ?"
            print("Running query:", query, "| Params:", (username, password))
            cursor.execute(query, (username, password))
            result = cursor.fetchone()
            conn.close()

            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            if result:
                self.wfile.write(b"<h2>Login successful! Welcome, " + username.encode() + b"</h2>")
            else:
                self.wfile.write(b"<h2>Login failed. Try again.</h2>")
            return

server = HTTPServer(("localhost", 8000), LoginHandler)
print("Server running at http://localhost:8000")
server.serve_forever()