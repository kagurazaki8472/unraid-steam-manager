import os
import subprocess
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, jsonify, Response

app = Flask(__name__)
BASE_DIR = "/serverdata/servers"
WEB_USER = os.environ.get("WEB_USER", "admin")
WEB_PASS = os.environ.get("WEB_PASS", "changeme")

def check_auth(username, password):
    return username == WEB_USER and password == WEB_PASS

def requires_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or not check_auth(auth.username, auth.password):
            return Response(
                "Authentication required", 401,
                {"WWW-Authenticate": 'Basic realm="LinuxGSM Manager"'}
            )
        return f(*args, **kwargs)
    return decorated

def get_servers():
    servers = []
    if not os.path.exists(BASE_DIR):
        return servers
    
    # Check active tmux sessions to see which servers are online
    try:
        tmux_out = subprocess.check_output(["tmux", "ls"], stderr=subprocess.DEVNULL).decode()
    except subprocess.CalledProcessError:
        tmux_out = ""

    for folder in sorted(os.listdir(BASE_DIR)):
        folder_path = os.path.join(BASE_DIR, folder)
        if not os.path.isdir(folder_path):
            continue
        
        # Find the LinuxGSM executable script (*server)
        lgsm_script = None
        for item in os.listdir(folder_path):
            if item.endswith("server") and os.path.isfile(os.path.join(folder_path, item)):
                lgsm_script = item
                break
        
        if lgsm_script:
            is_running = lgsm_script in tmux_out
            servers.append({
                "name": folder,
                "script": lgsm_script,
                "status": "Online" if is_running else "Offline"
            })
    return servers

@app.route("/")
@requires_auth
def index():
    return render_template("index.html", servers=get_servers())

@app.route("/install", methods=["POST"])
@requires_auth
def install_server():
    name = request.form.get("name", "").strip().replace(" ", "_")
    code = request.form.get("code", "").strip()
    if name and code:
        log_file = f"/tmp/install_{name}.log"
        cmd = f"manager add {name} {code} > {log_file} 2>&1 &"
        subprocess.Popen(cmd, shell=True)
    return redirect(url_for("index"))

@app.route("/action/<server>/<cmd>", methods=["POST"])
@requires_auth
def server_action(server, cmd):
    if cmd not in ["start", "stop", "restart", "update"]:
        return jsonify({"error": "Invalid command"}), 400
    
    folder_path = os.path.join(BASE_DIR, server)
    for item in os.listdir(folder_path):
        if item.endswith("server"):
            subprocess.Popen(
                [f"./{item}", cmd],
                cwd=folder_path,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            break
    return redirect(url_for("index"))

@app.route("/logs/<server>")
@requires_auth
def view_logs(server):
    # Check if an installation log exists first
    install_log = f"/tmp/install_{server}.log"
    if os.path.exists(install_log):
        with open(install_log, "r") as f:
            return jsonify({"logs": f.read()[-5000:]})

    log_dir = os.path.join(BASE_DIR, server, "log", "console")
    if os.path.exists(log_dir):
        log_files = sorted(os.listdir(log_dir))
        if log_files:
            latest_log = os.path.join(log_dir, log_files[-1])
            with open(latest_log, "r", errors="ignore") as f:
                return jsonify({"logs": f.read()[-5000:]})
    return jsonify({"logs": "No console logs found yet."})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=7681)
