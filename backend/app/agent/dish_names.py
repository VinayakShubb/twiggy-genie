"""The names of all dishes Twiggy sells, and a way to find them in a message."""

DISH_NAMES = (
    "Aloo Paratha, Bhel Puri, Butter Chicken, Chettinad Chicken, Chicken Kathi Roll, Chilli Paneer, Chocolate Brownie, "
    "Chole Bhature, Crab Masala, Dabeli, Dal Makhani, Egg Biryani, Egg Fried Rice, Fish Fry, Fruit Custard, "
    "Grilled Chicken Bowl, Gulab Jamun, Hyderabadi Chicken Biryani, Idli Sambar, Jeera Rice, Kadai Paneer, "
    "Kung Pao Chicken, Lemon Rice, Masala Dosa, Medu Vada, Millet Khichdi, Mutton Biryani, Mysore Masala Dosa, "
    "Paneer Biryani, Paneer Butter Masala, Paneer Tikka Salad, Pani Puri, Pav Bhaji, Peanut Chikki, Prawn Curry, "
    "Quinoa Salad, Rasmalai, Rava Upma, Rogan Josh, Schezwan Fried Rice, Sprouts Chaat, Vada Pav, Veg Dum Biryani, "
    "Veg Hakka Noodles, Veg Manchurian, Veg Thali"
)


def find_dish_names(text: str) -> list[str]:
    """Every dish named in the text, in the order they appear."""
    text = text.lower()
    found: dict[int, str] = {}
    # The longest name goes first, so "mysore masala dosa" is not also "masala dosa".
    for name in sorted(DISH_NAMES.lower().split(", "), key=len, reverse=True):
        position = text.find(name)
        if position >= 0:
            found[position] = name
            text = text.replace(name, "#" * len(name))
    return [found[position] for position in sorted(found)]
