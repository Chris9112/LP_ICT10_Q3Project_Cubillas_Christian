from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.parse
import re

PORT = 8000

teams = ["Blue Bears", "Red Bulldogs", "Yellow Tigers", "Green Hornets"]
players_list = [
    "Ethan Valdez", "Sophia Ramirez", "Lucas Mendoza", "Isabella Cruz",
    "Nathan Flores", "Ava Martinez", "Gabriel Santos", "Mia Lopez"
]

class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path in ["/", "/index.html"]:
            self.send_page("index.html")
        elif self.path == "/team.html":
            self.send_page("team.html")
        elif self.path == "/players.html":
            # Dynamically populate players
            html = open("players.html").read()
            player_cards = ""
            for i, player in enumerate(players_list):
                team = teams[i % len(teams)]
                player_cards += f"<div class='card'><h3>{player}</h3><p>{team}</p></div>"
            html = html.replace("<div id=\"players-list\">\n        <!-- Python server will populate this -->\n    </div>", player_cards)
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(html.encode())
        elif self.path == "/style.css":
            self.send_response(200)
            self.send_header("Content-type", "text/css")
            self.end_headers()
            with open("style.css", "rb") as f:
                self.wfile.write(f.read())

    def do_POST(self):
        length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(length)
        data = urllib.parse.parse_qs(post_data.decode())

        # Account Creation validation
        if self.path == "/validate":
            username = data.get("username", [""])[0]
            password = data.get("password", [""])[0]

            error = ""
            if len(username) < 7:
                error = "Username must be at least 7 characters."
            elif len(password) < 10:
                error = "Password must be at least 10 characters."
            elif not re.search(r"[A-Za-z]", password):
                error = "Password must contain at least one letter."
            elif not re.search(r"[0-9]", password):
                error = "Password must contain at least one number."

            if error:
                self.send_response(200)
                self.send_header("Content-type", "text/html")
                self.end_headers()
                self.wfile.write(f"<h2 style='color:red'>{error}</h2><a href='/'>Back</a>".encode())
            else:
                self.send_response(302)
                self.send_header('Location', '/team.html')
                self.end_headers()

        # Team Checker logic
        elif self.path == "/teamcheck":
            registered = data.get("registered", ["no"])[0] == "yes"
            medical = data.get("medical", ["no"])[0] == "yes"
            try:
                grade = int(data.get("grade", [0])[0])
            except:
                grade = 0
            section = data.get("section", [""])[0]

            if not registered:
                message = "❌ You must register online to join the Intramurals."
            elif not medical:
                message = "❌ You must secure a medical clearance."
            elif grade < 7 or grade > 10:
                message = "❌ Only students in Grades 7-10 may join."
            else:
                assigned_team = teams[grade % len(teams)]
                message = f"🎉 Congratulations, {section} Grade {grade}! You are eligible.<br>Your team is: {assigned_team}"

            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(f"""
                <div style='text-align:center; margin-top:50px; font-family:Arial;'>
                    <h2>{message}</h2>
                    <a href='/team.html'>Back to Checker</a>
                </div>
            """.encode())

    def send_page(self, filename):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        with open(filename, "rb") as f:
            self.wfile.write(f.read())

# Run the server
with HTTPServer(("", PORT), Handler) as httpd:
    print(f"Serving at port {PORT}")
    httpd.serve_forever()