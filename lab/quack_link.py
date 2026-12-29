"""Send a chosen move to a duck in C2's Quack dashboard, through Quack's own MCP server. Stop in Quack always wins, and this link never turns controls on."""
import asyncio, os, sys
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

URL = os.environ.get("QUACK_MCP", "http://127.0.0.1:8098/mcp")
STEPS = dict(kick=["kick left"], kick_left=["kick left"], kick_right=["kick right"], ground_pick=["ground pick"], turn=["turn left 90 degrees"], stand=["wait 2"], walk=["walk forward 3"])


async def send(move, side=0):
    if move == "kick" and side: move = "kick_left" if side > 0 else "kick_right"
    async with streamable_http_client(URL) as (r, w, *_):
        async with ClientSession(r, w) as s:
            await s.initialize()
            if move == "unsure": a = await s.call_tool("duck_wander", {"on": True})             # not sure: the duck's own behaviour
            else:
                await s.call_tool("duck_wander", {"on": False}); a = await s.call_tool("duck_perform", {"steps": STEPS[move]})
            return a.content[0].text


if __name__ == "__main__":
    for m in sys.argv[1:]: print(m, "->", asyncio.run(send(m))[:300].replace("\n", " "))
