"""Reload RExport inside the user's live Blender via Blender Lab's MCP socket bridge.

Tries the configured port (default 9876, or BLENDER_MCP_PORT / --port) first, then searches
up to 5 ports forward and 5 ports backward (e.g. 9871..9881) in case Blender bound a nearby port.
"""
import argparse
import json
import os
import socket
import sys

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 9876
PORT_SPAN = 5
DEFAULT_ADDON = "bl_ext.user_default.rexport"


def candidate_ports(base_port: int, span: int = PORT_SPAN) -> list[int]:
    """Return [base_port, base+1, base-1, ..., base+span, base-span] within valid TCP port range."""
    ports = [base_port]
    for offset in range(1, span + 1):
        for p in (base_port + offset, base_port - offset):
            if 1024 <= p <= 65535 and p not in ports:
                ports.append(p)
    return ports


def reload_code(addon_name: str, enable: bool = False) -> str:
    if enable:
        return (
            "import addon_utils, bpy, sys\n"
            f"name = {addon_name!r}\n"
            "try:\n"
            "    bpy.ops.preferences.addon_refresh()\n"
            "except Exception:\n"
            "    pass\n"
            "addon_utils.modules(refresh=True)\n"
            "addon_utils.disable(name, default_set=False)\n"
            "for m in [m for m in sys.modules if m == name or m.startswith(name + '.')]:\n"
            "    del sys.modules[m]\n"
            "addon_utils.enable(name, default_set=True)\n"
            "wm = getattr(bpy.context, 'window_manager', None)\n"
            "if wm is not None:\n"
            "    for win in wm.windows:\n"
            "        for area in win.screen.areas:\n"
            "            area.tag_redraw()\n"
            "result = {'enabled': name}\n"
        )
    return (
        "import addon_utils, bpy, sys\n"
        f"name = {addon_name!r}\n"
        "addon_utils.disable(name, default_set=False)\n"
        "for m in [m for m in sys.modules if m == name or m.startswith(name + '.')]:\n"
        "    del sys.modules[m]\n"
        "addon_utils.enable(name, default_set=False)\n"
        "wm = getattr(bpy.context, 'window_manager', None)\n"
        "if wm is not None:\n"
        "    for win in wm.windows:\n"
        "        for area in win.screen.areas:\n"
        "            area.tag_redraw()\n"
        "result = {'reloaded': name}\n"
    )


def execute_on_port(host: str, port: int, code: str, connect_timeout: float = 0.5, read_timeout: float = 10.0) -> dict:
    payload = (json.dumps({"type": "execute", "code": code, "strict_json": True}) + "\0").encode("utf-8")
    with socket.create_connection((host, port), timeout=connect_timeout) as sock:
        sock.settimeout(read_timeout)
        sock.sendall(payload)
        buf = bytearray()
        while b"\0" not in buf:
            chunk = sock.recv(65536)
            if not chunk:
                break
            buf.extend(chunk)
    raw = buf.split(b"\0", 1)[0].decode("utf-8")
    return json.loads(raw)


def reload_addon(addon_name: str = DEFAULT_ADDON, base_port: int = DEFAULT_PORT,
                 host: str = DEFAULT_HOST, enable: bool = False) -> int:
    code = reload_code(addon_name, enable=enable)
    ports = candidate_ports(base_port)
    last_error = None
    for port in ports:
        try:
            resp = execute_on_port(host, port, code)
        except OSError as exc:
            last_error = f"port {port}: {exc}"
            continue
        except json.JSONDecodeError as exc:
            last_error = f"port {port}: invalid response ({exc})"
            continue
        if resp.get("status") == "ok":
            print(f"Reloaded {addon_name} on {host}:{port}: {resp.get('result')}")
            return 0
        print(f"Blender MCP error on {host}:{port}: {resp}", file=sys.stderr)
        return 1
    print(f"Could not reach Blender MCP on {host} ports {ports[0]} (+/-{PORT_SPAN}): {last_error}", file=sys.stderr)
    return 2


def main() -> int:
    parser = argparse.ArgumentParser(description="Reload RExport in live Blender via Blender Lab MCP socket.")
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=int(os.environ.get("BLENDER_MCP_PORT", DEFAULT_PORT)))
    parser.add_argument("--addon", default=DEFAULT_ADDON)
    parser.add_argument("--enable", action="store_true", help="Refresh add-on modules and enable persistently")
    args = parser.parse_args()
    return reload_addon(args.addon, args.port, args.host, enable=args.enable)


if __name__ == "__main__":
    sys.exit(main())
