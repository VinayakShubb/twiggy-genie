"""Genie's flowchart. Each step says which step comes next, and LangGraph saves the chat at the end."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

from app.agent import steps_cart, steps_changes, steps_choose, steps_food, steps_order, steps_talk
from app.agent.state import ChatContext, ChatState
from app.config import get_settings

STEPS = {
    "listen": steps_order.listen,
    "understand": steps_food.understand,
    "decide": steps_food.decide,
    "find": steps_food.find,
    "choose": steps_choose.choose,
    "add_shown_dish": steps_choose.add_shown_dish,
    "order_usual": steps_choose.order_usual,
    "change_order": steps_changes.change_order,
    "start_next_order": steps_changes.start_next_order,
    "answer_question": steps_talk.answer_question,
    "change_cart": steps_cart.change_cart,
    "swap": steps_cart.swap,
    "preview": steps_order.preview,
    "place": steps_order.place,
    "track": steps_order.track,
    "ask_before_action": steps_order.ask_before_action,
    "run_action": steps_order.run_action,
    "nothing_to_confirm": steps_order.nothing_to_confirm,
    "decline": steps_order.decline,
}

# Every arrow in the flowchart. A step can't jump to a step that is not listed here.
ARROWS = {
    "listen": ["understand", "place", "run_action", "nothing_to_confirm", "decline", "reply"],
    "understand": ["decide"],
    "decide": [
        "find",
        "add_shown_dish",
        "change_order",
        "change_cart",
        "swap",
        "preview",
        "place",
        "track",
        "ask_before_action",
        "run_action",
        "answer_question",
        "order_usual",
        "reply",
    ],
    "find": ["choose", "preview", "reply"],
    "choose": ["preview", "reply"],
    "add_shown_dish": ["preview", "reply"],
    "order_usual": ["preview", "reply"],
    "change_order": ["find", "preview", "reply"],
    "answer_question": ["preview", "track", "reply"],
    "change_cart": ["preview", "reply"],
    "swap": ["find", "preview", "reply"],
    "preview": ["reply"],
    "place": ["preview", "track", "start_next_order", "reply"],
    "start_next_order": ["preview", "reply"],
    "track": ["nothing_to_confirm", "reply"],
    "ask_before_action": ["reply"],
    "run_action": ["preview", "reply"],
    "nothing_to_confirm": ["preview", "reply"],
    "decline": ["reply"],
}


def get_next_step(state: ChatState) -> str:
    """The step that the last step asked for."""
    return state["next_step"]


def build_graph(chat_memory: BaseCheckpointSaver) -> CompiledStateGraph:
    """Connect the steps. chat_memory is where chats are saved."""
    graph = StateGraph(ChatState, context_schema=ChatContext)
    for name, step in STEPS.items():
        graph.add_node(name, step)
    graph.add_node("reply", steps_order.reply)
    graph.add_edge(START, "listen")
    for name, next_steps in ARROWS.items():
        graph.add_conditional_edges(name, get_next_step, next_steps)
    graph.add_edge("reply", END)
    return graph.compile(checkpointer=chat_memory)


@asynccontextmanager
async def open_chat_memory() -> AsyncIterator[BaseCheckpointSaver]:
    """Save chats in our Postgres database, so they survive a server restart."""
    pool = AsyncConnectionPool(
        get_settings().database_url,
        min_size=1,
        max_size=4,
        open=False,
        # Neon closes idle connections, so check each one before using it.
        check=AsyncConnectionPool.check_connection,
        # Neon's pooler shares connections between clients, which breaks prepared statements.
        kwargs={"autocommit": True, "prepare_threshold": None, "row_factory": dict_row},
    )
    async with pool:
        chat_memory = AsyncPostgresSaver(pool)
        await chat_memory.setup()
        yield chat_memory
