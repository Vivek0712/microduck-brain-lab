"""Quack's own dashboard with one simulated duck, on this computer only, so that Brain Lab can ask it to move.   python lab/quack.py [port]
Needs a Quack checkout that has /mcp (QUACK_MCP_REPO) and its requirements. Quack is not changed."""
import os, pathlib, sys
HOME = pathlib.Path(__file__).resolve().parent.parent; PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8098
sys.path.insert(0, str(pathlib.Path(os.environ["QUACK_MCP_REPO"]).expanduser())); sys.dont_write_bytecode = True
from app.__main__ import dashboard_server
from app.config import Config
from app.server import create_app
data = HOME / "runs/quack"; data.mkdir(parents=True, exist_ok=True)
print(f"Quack on http://127.0.0.1:{PORT}", flush=True)
dashboard_server(create_app(Config("duck", "Brain duck", f"http://127.0.0.1:{PORT}", data, preview=True)), PORT).run()
