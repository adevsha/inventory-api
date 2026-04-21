# inventory-api

A lightweight REST API for managing an inventory catalogue. It's intentionally small — one endpoint, one file, no database — so you can read the whole thing in minutes and start experimenting straight away.

It's useful as a teaching sample, as a companion service in a larger demo stack, or as a starting point for your own inventory tooling.

---

## Table of contents

1. [What you'll see](#1-what-youll-see)
2. [How the pieces fit together](#2-how-the-pieces-fit-together)
3. [Quick start (2 minutes)](#3-quick-start-2-minutes)
4. [First walkthrough](#4-first-walkthrough)
5. [API reference](#5-api-reference)
6. [Running without Docker](#6-running-without-docker)
7. [Project layout](#7-project-layout)
8. [Troubleshooting](#8-troubleshooting)
9. [Shutting down and resetting](#9-shutting-down-and-resetting)

---

## 1. What you'll see

When the service is running, you have:

- A web API at `http://localhost:8000` with a single `/inventory` endpoint.
- Ten pre-loaded inventory items covering electronics, furniture, and stationery — no setup required.
- Full CRUD: list everything, add a new item, update fields in place, or delete by id.
- Interactive API docs at `http://localhost:8000/docs` that you can try without writing any code.

Everything runs inside a Docker container. Nothing gets installed on your machine except Docker itself.

> **A note on persistence.** The inventory lives in memory — it resets to the 10 seeded items every time the container restarts. That's by design for a demo: you always start from a known state. If you need durability, see [Running without Docker](#6-running-without-docker) for where to wire in a database.

---

## 2. How the pieces fit together

```
                  ┌───────────────────────────────┐
   curl / browser ─►  FastAPI (port 8000)          │
                  │                               │
                  │   GET    /inventory           │
                  │   POST   /inventory           │  ── in-memory dict (seeded with 10 items)
                  │   PATCH  /inventory/{id}      │
                  │   DELETE /inventory/{id}      │
                  └───────────────────────────────┘
```

The service joins the external Docker network `demo-rest_default`. That means it can reach — and be reached by — any other container on that network (for example, the `demo-rest` API stack) without any extra configuration.

---

## 3. Quick start (2 minutes)

### What you need

- **Docker** with `docker compose` (Docker Desktop includes both). Nothing else.

### Make sure the shared network exists

This service attaches to an external Docker network. If you haven't started `demo-rest` yet, create the network manually first:

```bash
docker network create demo-rest_default
```

If the network already exists (because `demo-rest` is running), skip this step — Docker will tell you the network is already there.

### Bring the service up

From this project folder:

```bash
docker compose up -d --build
```

The first run pulls the base image and installs dependencies — expect about 30–60 seconds. Subsequent runs start in seconds.

When it's ready, check it's alive:

```bash
curl http://localhost:8000/inventory
```

You should see a JSON array of 10 items. Open the interactive docs in a browser: **http://localhost:8000/docs**.

---

## 4. First walkthrough

Each step below is a copy-paste command. Run them in order to get a feel for the full lifecycle.

### Step 1: List the seeded inventory

```bash
curl -s http://localhost:8000/inventory | python3 -m json.tool
```

You'll get back 10 items. Each looks like this:

```json
{
  "id": 1,
  "name": "Laptop Pro 15",
  "category": "Electronics",
  "quantity": 25,
  "price": 1299.99
}
```

### Step 2: Add a new item

```bash
curl -s -X POST http://localhost:8000/inventory \
  -H 'Content-Type: application/json' \
  -d '{"name":"HDMI Cable 2m","category":"Electronics","quantity":300,"price":12.99}'
```

The response is the created record, including the auto-assigned `id`:

```json
{"id": 11, "name": "HDMI Cable 2m", "category": "Electronics", "quantity": 300, "price": 12.99}
```

### Step 3: Update a field on an existing item

Only send the fields you want to change — everything else stays the same. Drop the price on item `11`:

```bash
curl -s -X PATCH http://localhost:8000/inventory/11 \
  -H 'Content-Type: application/json' \
  -d '{"price": 9.99}'
```

```json
{"id": 11, "name": "HDMI Cable 2m", "category": "Electronics", "quantity": 300, "price": 9.99}
```

### Step 4: Delete an item

```bash
curl -s -X DELETE http://localhost:8000/inventory/11
# HTTP 204 No Content — no response body, item is gone
```

Try to fetch or delete it again and you'll get a `404`:

```bash
curl -s -X DELETE http://localhost:8000/inventory/11
# {"detail":"Item not found"}  (HTTP 404)
```

---

## 5. API reference

All requests and responses use JSON. No authentication is required.

### `GET /inventory`

Returns the full list of inventory items.

**Response `200`**
```json
[
  {"id": 1, "name": "Laptop Pro 15", "category": "Electronics", "quantity": 25, "price": 1299.99},
  ...
]
```

---

### `POST /inventory`

Creates a new inventory item. The `id` is assigned automatically.

**Request body** (all fields required)

| Field | Type | Description |
|---|---|---|
| `name` | string | Display name of the item |
| `category` | string | Grouping label (e.g. `"Electronics"`) |
| `quantity` | integer | Units currently in stock |
| `price` | float | Unit price |

**Response `201`** — the created item including its new `id`.

---

### `PATCH /inventory/{id}`

Partially updates an existing item. Send only the fields you want to change.

**Path parameter** — `id`: integer id of the item to update.

**Request body** (all fields optional)

| Field | Type |
|---|---|
| `name` | string |
| `category` | string |
| `quantity` | integer |
| `price` | float |

**Response `200`** — the full updated item.  
**Response `404`** — `{"detail": "Item not found"}` if the id doesn't exist.

---

### `DELETE /inventory/{id}`

Removes an item from the inventory.

**Path parameter** — `id`: integer id of the item to delete.

**Response `204`** — no content; the item has been removed.  
**Response `404`** — `{"detail": "Item not found"}` if the id doesn't exist.

---

### Seeded items

The following 10 items are loaded on every startup:

| id | Name | Category | Quantity | Price |
|---|---|---|---|---|
| 1 | Laptop Pro 15 | Electronics | 25 | $1,299.99 |
| 2 | Wireless Mouse | Electronics | 150 | $29.99 |
| 3 | Standing Desk | Furniture | 40 | $449.00 |
| 4 | Ergonomic Chair | Furniture | 30 | $389.00 |
| 5 | USB-C Hub | Electronics | 200 | $49.99 |
| 6 | Mechanical Keyboard | Electronics | 75 | $129.99 |
| 7 | Monitor 27" | Electronics | 60 | $599.00 |
| 8 | Notebook A5 | Stationery | 500 | $4.99 |
| 9 | Ballpoint Pens x10 | Stationery | 300 | $8.99 |
| 10 | Webcam HD | Electronics | 90 | $89.99 |

---

## 6. Running without Docker

Use this if you want to run the API directly on your machine — for example, to iterate quickly with hot reload.

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and Python 3.12+.

2. Install dependencies:

   ```bash
   uv pip install -r pyproject.toml
   ```

3. Start the server with hot reload:

   ```bash
   uvicorn main:app --reload
   ```

The API is now available at `http://localhost:8000`.

---

## 7. Project layout

```
inventory-api/
├── main.py            # Everything: FastAPI app, seed data, all four route handlers
├── pyproject.toml     # Python dependencies (managed by uv)
├── Dockerfile         # Builds the API image using uv for fast, reproducible installs
├── docker-compose.yml # Wires up the container and attaches it to demo-rest_default
└── .dockerignore      # Keeps .git and __pycache__ out of the image
```

The entire application fits in `main.py`. There is no separate database, migration system, or config file — the seed data is a plain Python dict at the top of the file.

---

## 8. Troubleshooting

**`network demo-rest_default declared as external, but could not be found`**  
The external Docker network doesn't exist yet. Create it manually:
```bash
docker network create demo-rest_default
```
Then run `docker compose up -d --build` again.

**The container starts but `curl http://localhost:8000/inventory` returns nothing.**  
Check the logs:
```bash
docker compose logs inventory-api
```
The most common cause is a port conflict — something else is already using port `8000`. Stop the other service or change the host port in `docker-compose.yml` (e.g. `"8080:8000"`).

**My changes to `main.py` aren't reflected after restarting.**  
The container uses a baked-in image. Rebuild it:
```bash
docker compose up -d --build
```

**I added items and want to reset back to the 10 seeded records.**  
Restart the container — the in-memory store reinitialises on every startup:
```bash
docker compose restart inventory-api
```

---

## 9. Shutting down and resetting

```bash
# Stop the container (data resets on next startup anyway)
docker compose down

# Rebuild the image after code changes, then start
docker compose up -d --build

# Restart without rebuilding (resets inventory to seed data)
docker compose restart inventory-api
```

## Interactive docs

FastAPI auto-generates two documentation UIs — no extra tools needed:

- **Swagger UI**: http://localhost:8000/docs — try every endpoint directly in the browser.
- **ReDoc**: http://localhost:8000/redoc — a clean, read-only reference view.
