"""Starts the app: REST routes, error handling and the MCP server in one process."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.agent.graph import build_graph, open_chat_memory
from app.api import auth, cart, catalog, chat, eval, health, orders, profile, voice
from app.config import get_settings
from app.db import engine
from app.errors import register_error_handlers
from app.mcp_server import create_mcp_app, mcp

mcp_app = create_mcp_app()


@asynccontextmanager
async def run_background_services(app: FastAPI) -> AsyncIterator[None]:
    """Keep the MCP server and Genie running while the app is up, then close the database connections."""
    # A mounted app's own startup code never runs, so the MCP server is started here.
    async with mcp.session_manager.run(), open_chat_memory() as chat_memory:
        app.state.genie = build_graph(chat_memory)
        yield
    await engine.dispose()


app = FastAPI(title="Twiggy Genie API", lifespan=run_background_services)
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().allowed_origin_list,
    allow_methods=["*"],
    allow_headers=["*"],
)
register_error_handlers(app)

for api_module in (health, auth, profile, eval, catalog, cart, orders, chat, voice):
    app.include_router(api_module.router)

# This goes last. It catches every path the routes above don't, and answers at exactly /mcp.
app.mount("/", mcp_app)
