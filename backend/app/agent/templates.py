"""Sentences about money and orders. They are filled in by code, so a model can't change a number."""

from app.schemas import OrderLine


def describe_items(lines: list[OrderLine]) -> str:
    """List the dishes, such as "2 x Masala Dosa, 1 x Idli Sambar"."""
    return ", ".join(f"{line.quantity} x {line.name}" for line in lines)


def build_confirm_prompt(
    restaurant_name: str, lines: list[OrderLine], total: int, eta_minutes: int, address: str, warnings: list[str]
) -> str:
    """The question a user must answer with yes before an order is placed."""
    sentences = [
        f"Your order from {restaurant_name}: {describe_items(lines)}.",
        f"Total ₹{total}, arriving in about {eta_minutes} min to {address}.",
        *warnings,
        "Shall I place it?",
    ]
    return " ".join(sentences)


def build_second_confirm_message(total: int, item_count: int, limit: int) -> str:
    """The extra question for a large order."""
    return (
        f"This order is ₹{total} for {item_count} items, which is over ₹{limit}. "
        "Ask the user to say yes a second time before placing it."
    )
