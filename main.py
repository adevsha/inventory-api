from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="Inventory API")

# In-memory store seeded with 10 records
inventory: dict[int, dict] = {
    i: {"id": i, "name": name, "category": category, "quantity": qty, "price": price}
    for i, (name, category, qty, price) in enumerate(
        [
            ("Laptop Pro 15", "Electronics", 25, 1299.99),
            ("Wireless Mouse", "Electronics", 150, 29.99),
            ("Standing Desk", "Furniture", 40, 449.00),
            ("Ergonomic Chair", "Furniture", 30, 389.00),
            ("USB-C Hub", "Electronics", 200, 49.99),
            ("Mechanical Keyboard", "Electronics", 75, 129.99),
            ("Monitor 27\"", "Electronics", 60, 599.00),
            ("Notebook A5", "Stationery", 500, 4.99),
            ("Ballpoint Pens x10", "Stationery", 300, 8.99),
            ("Webcam HD", "Electronics", 90, 89.99),
        ],
        start=1,
    )
}

_next_id = len(inventory) + 1


class ItemCreate(BaseModel):
    name: str
    category: str
    quantity: int
    price: float


class ItemPatch(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    quantity: Optional[int] = None
    price: Optional[float] = None


@app.get("/inventory")
def list_items():
    return list(inventory.values())


@app.post("/inventory", status_code=201)
def create_item(item: ItemCreate):
    global _next_id
    record = {"id": _next_id, **item.model_dump()}
    inventory[_next_id] = record
    _next_id += 1
    return record


@app.patch("/inventory/{item_id}")
def update_item(item_id: int, patch: ItemPatch):
    if item_id not in inventory:
        raise HTTPException(status_code=404, detail="Item not found")
    updates = {k: v for k, v in patch.model_dump().items() if v is not None}
    inventory[item_id].update(updates)
    return inventory[item_id]


@app.delete("/inventory/{item_id}", status_code=204)
def delete_item(item_id: int):
    if item_id not in inventory:
        raise HTTPException(status_code=404, detail="Item not found")
    del inventory[item_id]
