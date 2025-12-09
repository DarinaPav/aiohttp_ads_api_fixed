from aiohttp import web
from . import handlers
from .database import create_table
import asyncio

async def init_app():
    await create_table()

    app = web.Application()
    app.add_routes(handlers.routes)

    return app

def main():
    app = asyncio.run(init_app())
    web.run_app(app, host="0.0.0.0", port=8080)

if __name__ == "__main__":
    main()