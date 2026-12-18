ITEMS = []


def load_items():
    return ITEMS


def save_item(name, price):
    item = {"name": name, "price": round(price, 2)}
    ITEMS.append(item)
    return item
