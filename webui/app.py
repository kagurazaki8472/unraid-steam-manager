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
    
    try:
        tmux_out = subprocess.check_output(["tmux", "ls"], stderr=subprocess.DEVNULL).decode()
    except subprocess.CalledProcessError:
        tmux_out = ""

    for folder in sorted(os.listdir(BASE_DIR)):
        folder_path = os.path.join(BASE_DIR, folder)
        if not os.path.isdir(folder_path):
            continue
        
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

@app.route("/configs/<server>")
@requires_auth
def list_configs(server):
    server_root = os.path.abspath(os.path.join(BASE_DIR, server))
    if not server_root.startswith(os.path.abspath(BASE_DIR)):
        return jsonify({"error": "Invalid server path"}), 400

    config_files = []
    # Scan LinuxGSM config folder and game serverfiles folder for .cfg, .ini, .json, .properties
    allowed_exts = (".cfg", ".ini", ".json", ".properties", ".yaml", ".yml")
    for root, dirs, files in os.walk(server_root):
        # Skip heavy binary/asset folders to keep scanning instant
        dirs[:] = [d for d in dirs if d not in ("steamcmd", "log", "backup", "tmp")]
        for file in files:
            if file.endswith(allowed_exts):
                rel_path = os.path.relpath(os.path.join(root, file), server_root)
                config_files.append(rel_path)

    return jsonify({"files": sorted(config_files)})

@app.route("/config_content/<server>", methods=["GET", "POST"])
@requires_auth
def config_content(server):
    rel_path = request.args.get("file", "")
    server_root = os.path.abspath(os.path.join(BASE_DIR, server))
    target_path = os.path.abspath(os.path.join(server_root, rel_path))

    # Prevent directory traversal attacks
    if not target_path.startswith(server_root) or not os.path.isfile(target_path):
        return jsonify({"error": "Invalid file path"}), 400

    if request.method == "POST":
        new_content = request.json.get("content", "")
        with open(target_path, "w", encoding="utf-8") as f:
            f.write(new_content)
        return jsonify({"status": "Saved successfully!"})

    with open(target_path, "r", encoding="utf-8", errors="ignore") as f:
        return jsonify({"content": f.read()})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=7681)
