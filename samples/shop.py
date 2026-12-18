from fastapi import FastAPI
import helpers

app = FastAPI()


@app.get("/items")
def list_items():
    return helpers.load_items()


@app.post("/items")
def add_item(name: str, price: float):
    return helpers.save_item(name, price)
