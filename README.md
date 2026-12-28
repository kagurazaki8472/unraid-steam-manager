# Unraid Steam Server Manager

A lightweight Docker container for Unraid that bundles **SteamCMD**, **LinuxGSM**, and a **ttyd web terminal** to install, update, and manage multiple Steam dedicated game servers from one browser interface.

## Installation on Unraid

1. Download `steam-server-manager.xml` into your Unraid server's user templates folder:
   ```bash
   wget -O /boot/config/plugins/dockerMan/templates-user/my-steam-Server-Manager.xml https://githubusercontent.com/kagurazaki8472/unraid-steam-manager/steam-server-manager.xml
   ```
2. In the Unraid WebUI, go to **Docker** -> **Add Container**.
3. Under **Template**, select **Steam-Server-Manager**.
4. User (admin), Change the default `WEB_PASS` (`changeme`) to a secure password.
5. Add the required **TCP/UDP Ports** for each Steam game server you plan to host.
6. Click **Apply**.

## Usage

Open the **WebUI** from your Unraid Docker tab (`http://<UNRAID-IP>:7681`) and log in with your `WEB_USER` and `WEB_PASS`.

### Install a New Game Server
Look up your game's server code on [LinuxGSM](https://linuxgsm.com) (e.g., `vhserver` for Valheim, `pzserver` for Project Zomboid) and run:
```bash
manager add <folder-name> <lgsm-code>
```
Example:
```bash
manager add valheim vhserver
```

### Manage Installed Servers
Navigate to `/serverdata/servers/<folder-name>` and use standard LinuxGSM commands:
* `./vhserver start` — Start the server
* `./vhserver stop` — Stop the server
* `./vhserver restart` — Restart the server
* `./vhserver update` — Update game files via SteamCMD
* `./vhserver console` — Attach to live console (`Ctrl+B` then `D` to detach)
* `./vhserver details` — View server status, ports, and resource usage
