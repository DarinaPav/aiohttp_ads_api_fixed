from aiohttp import web
import json
import aiosqlite
from datetime import datetime
from .models import AdCreate, AdUpdate

routes = web.RouteTableDef()

@routes.post('/ad')
async def create_ad(request):
    try:
        data = await request.json()
    except json.JSONDecodeError:
        raise web.HTTPBadRequest(text=json.dumps({"error": "Invalid JSON"}), content_type="application/json")

    ad = AdCreate(**data)

    created_at = datetime.now().isoformat()

    async with aiosqlite.connect("data/ads.db") as db:
        await db.execute(
            """
            INSERT INTO ads (title, description, created_at, owner)
            VALUES (?, ?, ?, ?)
            """,
            (ad.title, ad.description, created_at, ad.owner)
        )
        await db.commit()

        cursor = await db.execute("SELECT last_insert_rowid();")
        ad_id = (await cursor.fetchone())[0]

    return web.json_response({"id": ad_id, "status": "created"}, status=201)

@routes.get('/ad/{id}')
async def get_ad(request):
    ad_id = int(request.match_info["id"])

    async with aiosqlite.connect("data/ads.db") as db:
        cursor = await db.execute("SELECT * FROM ads WHERE id = ?", (ad_id,))
        row = await cursor.fetchone()

        if row is None:
            raise web.HTTPNotFound(text=json.dumps({"error": "Ad not found"}), content_type="application/json")

        ad = {
            "id": row[0],
            "title": row[1],
            "description": row[2],
            "created_at": row[3],
            "owner": row[4]
        }

    return web.json_response(ad)

@routes.patch('/ad/{id}')
async def update_ad(request):
    ad_id = int(request.match_info["id"])

    try:
        data = await request.json()
    except json.JSONDecodeError:
        raise web.HTTPBadRequest(text=json.dumps({"error": "Invalid JSON"}), content_type="application/json")

    ad_update = AdUpdate(**data)

    updates = ad_update.dict(exclude_unset=True)
    if not updates:
        return web.json_response({"status": "nothing to update"})

    set_clause = ", ".join([f"{key} = ?" for key in updates.keys()])
    values = list(updates.values()) + [ad_id]

    async with aiosqlite.connect("data/ads.db") as db:
        cursor = await db.execute("SELECT 1 FROM ads WHERE id = ?", (ad_id,))
        if await cursor.fetchone() is None:
            raise web.HTTPNotFound(text=json.dumps({"error": "Ad not found"}), content_type="application/json")

        await db.execute(f"UPDATE ads SET {set_clause} WHERE id = ?", values)
        await db.commit()

    return web.json_response({"status": "updated"})

@routes.delete('/ad/{id}')
async def delete_ad(request):
    ad_id = int(request.match_info["id"])

    async with aiosqlite.connect("data/ads.db") as db:
        cursor = await db.execute("SELECT 1 FROM ads WHERE id = ?", (ad_id,))
        if await cursor.fetchone() is None:
            raise web.HTTPNotFound(text=json.dumps({"error": "Ad not found"}), content_type="application/json")

        await db.execute("DELETE FROM ads WHERE id = ?", (ad_id,))
        await db.commit()

    return web.json_response({"status": "deleted"})