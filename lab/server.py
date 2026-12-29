"""Brain Lab on this computer.   python lab/server.py [port]     (needs a Quack checkout, see README)"""
import asyncio, json, multiprocessing, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import play
SITE = pathlib.Path(__file__).resolve().parent.parent / "site"


def make_app(port):
    from fastapi import FastAPI, Request
    from fastapi.responses import JSONResponse
    from fastapi.staticfiles import StaticFiles
    app, pool = FastAPI(docs_url=None, redoc_url=None, openapi_url=None), ProcessPoolExecutor(1, mp_context=multiprocessing.get_context("spawn"))
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    @app.middleware("http")
    async def only_this_computer(request: Request, go):
        origin = request.headers.get("origin")
        if request.headers.get("host") not in hosts or origin and origin.split("://")[-1] not in hosts:
            return JSONResponse({"error": "only for this computer"}, 403)
        answer = await go(request); answer.headers["Cache-Control"] = "no-cache"; return answer

    @app.post("/api/run")
    async def run(request: Request):
        try:
            q = json.loads((await request.body())[:200] or b"{}"); kind, eye, reader = str(q.get("kind", "any")), q.get("eye", "tribe"), q.get("reader", "nearest")
            if eye not in ("tribe", "vjepa", "random") or reader not in ("nearest", "sparrow"): raise ValueError
        except (ValueError, AttributeError):
            return JSONResponse({"error": "that is not a scene"}, 400)
        return JSONResponse(await asyncio.get_running_loop().run_in_executor(pool, play.for_page, kind, eye, reader))
    @app.post("/api/quack")
    async def quack(request: Request):
        import quack_link
        try:
            q = json.loads((await request.body())[:200]); move, side = q["move"], float(q.get("side", 0))
            if move not in quack_link.STEPS and move != "unsure": raise ValueError
        except (ValueError, KeyError, TypeError):
            return JSONResponse({"error": "that is not a move"}, 400)
        try:
            return JSONResponse({"answer": await asyncio.wait_for(quack_link.send(move, side), 25)})
        except Exception:
            return JSONResponse({"error": "Quack did not answer. Is it running on port 8098?"}, 502)
    app.mount("/", StaticFiles(directory=SITE, html=True))
    return app


if __name__ == "__main__":
    import uvicorn
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8097
    print(f"Brain Lab on http://127.0.0.1:{port}", flush=True)
    uvicorn.run(make_app(port), host="127.0.0.1", port=port, log_level="warning")
