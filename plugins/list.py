import aiohttp
from hydrogram import Client, filters
from hydrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from hydrogram.errors import MessageNotModified
from pymongo import UpdateOne
from config import Config
from database import movies_col, fetch_tmdb_meta, build_movie_doc
from template import to_small_caps

# --- RAW MARVEL LIST WITH SAGA LABELS & SAGA RANKS ---
RAW_MARVEL_LIST = [
    # MCU + DEFENDERS SAGA (Ranks 1 - 38)
    {"order": 1, "saga_rank": 1, "saga": "MCU + Defenders Saga", "title": "Captain America: The First Avenger"},
    {"order": 2, "saga_rank": 2, "saga": "MCU + Defenders Saga", "title": "Captain Marvel"},
    {"order": 3, "saga_rank": 3, "saga": "MCU + Defenders Saga", "title": "Iron Man"},
    {"order": 4, "saga_rank": 4, "saga": "MCU + Defenders Saga", "title": "Iron Man 2"},
    {"order": 5, "saga_rank": 5, "saga": "MCU + Defenders Saga", "title": "The Incredible Hulk"},
    {"order": 6, "saga_rank": 6, "saga": "MCU + Defenders Saga", "title": "Thor"},
    {"order": 7, "saga_rank": 7, "saga": "MCU + Defenders Saga", "title": "The Avengers"},
    {"order": 8, "saga_rank": 8, "saga": "MCU + Defenders Saga", "title": "Iron Man 3"},
    {"order": 9, "saga_rank": 9, "saga": "MCU + Defenders Saga", "title": "Thor: The Dark World"},
    {"order": 10, "saga_rank": 10, "saga": "MCU + Defenders Saga", "title": "Captain America: The Winter Soldier"},
    {"order": 11, "saga_rank": 11, "saga": "MCU + Defenders Saga", "title": "Guardians of the Galaxy"},
    {"order": 12, "saga_rank": 12, "saga": "MCU + Defenders Saga", "title": "Guardians of the Galaxy Vol. 2"},
    {"order": 13, "saga_rank": 13, "saga": "MCU + Defenders Saga", "title": "I Am Groot - Season 1"},
    {"order": 14, "saga_rank": 14, "saga": "MCU + Defenders Saga", "title": "I Am Groot - Season 2"},
    {"order": 15, "saga_rank": 15, "saga": "MCU + Defenders Saga", "title": "Daredevil - Season 1"},
    {"order": 16, "saga_rank": 16, "saga": "MCU + Defenders Saga", "title": "Jessica Jones - Season 1"},
    {"order": 17, "saga_rank": 17, "saga": "MCU + Defenders Saga", "title": "Avengers: Age of Ultron"},
    {"order": 18, "saga_rank": 18, "saga": "MCU + Defenders Saga", "title": "Ant-Man"},
    {"order": 19, "saga_rank": 19, "saga": "MCU + Defenders Saga", "title": "Daredevil - Season 2"},
    {"order": 20, "saga_rank": 20, "saga": "MCU + Defenders Saga", "title": "Luke Cage - Season 1"},
    {"order": 21, "saga_rank": 21, "saga": "MCU + Defenders Saga", "title": "Iron Fist - Season 1"},
    {"order": 22, "saga_rank": 22, "saga": "MCU + Defenders Saga", "title": "The Defenders"},
    {"order": 23, "saga_rank": 23, "saga": "MCU + Defenders Saga", "title": "The Punisher - Season 1"},
    {"order": 24, "saga_rank": 24, "saga": "MCU + Defenders Saga", "title": "Captain America: Civil War"},
    {"order": 25, "saga_rank": 25, "saga": "MCU + Defenders Saga", "title": "Black Widow"},
    {"order": 26, "saga_rank": 26, "saga": "MCU + Defenders Saga", "title": "Black Panther"},
    {"order": 27, "saga_rank": 27, "saga": "MCU + Defenders Saga", "title": "Spider-Man: Homecoming"},
    {"order": 28, "saga_rank": 28, "saga": "MCU + Defenders Saga", "title": "Doctor Strange"},
    {"order": 29, "saga_rank": 29, "saga": "MCU + Defenders Saga", "title": "Jessica Jones - Season 2"},
    {"order": 30, "saga_rank": 30, "saga": "MCU + Defenders Saga", "title": "Luke Cage - Season 2"},
    {"order": 31, "saga_rank": 31, "saga": "MCU + Defenders Saga", "title": "Iron Fist - Season 2"},
    {"order": 32, "saga_rank": 32, "saga": "MCU + Defenders Saga", "title": "Daredevil - Season 3"},
    {"order": 33, "saga_rank": 33, "saga": "MCU + Defenders Saga", "title": "The Punisher - Season 2"},
    {"order": 34, "saga_rank": 34, "saga": "MCU + Defenders Saga", "title": "Jessica Jones - Season 3"},
    {"order": 35, "saga_rank": 35, "saga": "MCU + Defenders Saga", "title": "Thor: Ragnarok"},
    {"order": 36, "saga_rank": 36, "saga": "MCU + Defenders Saga", "title": "Ant-Man and the Wasp"},
    {"order": 37, "saga_rank": 37, "saga": "MCU + Defenders Saga", "title": "Avengers: Infinity War"},
    {"order": 38, "saga_rank": 38, "saga": "MCU + Defenders Saga", "title": "Avengers: Endgame"},

    # MULTIVERSE SAGA (Ranks 1 - 32)
    {"order": 39, "saga_rank": 1, "saga": "Multiverse Saga", "title": "Loki - Season 1"},
    {"order": 40, "saga_rank": 2, "saga": "Multiverse Saga", "title": "What If...? - Season 1"},
    {"order": 41, "saga_rank": 3, "saga": "Multiverse Saga", "title": "WandaVision"},
    {"order": 42, "saga_rank": 4, "saga": "Multiverse Saga", "title": "Shang-Chi and the Legend of the Ten Rings"},
    {"order": 43, "saga_rank": 5, "saga": "Multiverse Saga", "title": "The Falcon and the Winter Soldier"},
    {"order": 44, "saga_rank": 6, "saga": "Multiverse Saga", "title": "Spider-Man: Far From Home"},
    {"order": 45, "saga_rank": 7, "saga": "Multiverse Saga", "title": "Eternals"},
    {"order": 46, "saga_rank": 8, "saga": "Multiverse Saga", "title": "Spider-Man: No Way Home"},
    {"order": 47, "saga_rank": 9, "saga": "Multiverse Saga", "title": "Doctor Strange in the Multiverse of Madness"},
    {"order": 48, "saga_rank": 10, "saga": "Multiverse Saga", "title": "Hawkeye"},
    {"order": 49, "saga_rank": 11, "saga": "Multiverse Saga", "title": "Moon Knight"},
    {"order": 50, "saga_rank": 12, "saga": "Multiverse Saga", "title": "Black Panther: Wakanda Forever"},
    {"order": 51, "saga_rank": 13, "saga": "Multiverse Saga", "title": "Echo"},
    {"order": 52, "saga_rank": 14, "saga": "Multiverse Saga", "title": "She-Hulk: Attorney at Law"},
    {"order": 53, "saga_rank": 15, "saga": "Multiverse Saga", "title": "Ms. Marvel"},
    {"order": 54, "saga_rank": 16, "saga": "Multiverse Saga", "title": "Thor: Love and Thunder"},
    {"order": 55, "saga_rank": 17, "saga": "Multiverse Saga", "title": "Werewolf by Night"},
    {"order": 56, "saga_rank": 18, "saga": "Multiverse Saga", "title": "The Guardians of the Galaxy Holiday Special"},
    {"order": 57, "saga_rank": 19, "saga": "Multiverse Saga", "title": "Ant-Man and the Wasp: Quantumania"},
    {"order": 58, "saga_rank": 20, "saga": "Multiverse Saga", "title": "Guardians of the Galaxy Vol. 3"},
    {"order": 59, "saga_rank": 21, "saga": "Multiverse Saga", "title": "Secret Invasion"},
    {"order": 60, "saga_rank": 22, "saga": "Multiverse Saga", "title": "The Marvels"},
    {"order": 61, "saga_rank": 23, "saga": "Multiverse Saga", "title": "Loki - Season 2"},
    {"order": 62, "saga_rank": 24, "saga": "Multiverse Saga", "title": "What If...? - Season 2"},
    {"order": 63, "saga_rank": 25, "saga": "Multiverse Saga", "title": "What If...? - Season 3"},
    {"order": 64, "saga_rank": 26, "saga": "Multiverse Saga", "title": "Agatha All Along"},
    {"order": 65, "saga_rank": 27, "saga": "Multiverse Saga", "title": "Daredevil: Born Again - Season 1"},
    {"order": 66, "saga_rank": 28, "saga": "Multiverse Saga", "title": "Captain America: Brave New World"},
    {"order": 67, "saga_rank": 29, "saga": "Multiverse Saga", "title": "Thunderbolts*"},
    {"order": 68, "saga_rank": 30, "saga": "Multiverse Saga", "title": "Daredevil: Born Again - Season 2"},
    {"order": 69, "saga_rank": 31, "saga": "Multiverse Saga", "title": "Spider-Man: Brand New Day"},
    {"order": 70, "saga_rank": 32, "saga": "Multiverse Saga", "title": "Vision Quest"},

    # FANTASTIC FOUR UNIVERSE (Rank 1)
    {"order": 71, "saga_rank": 1, "saga": "Fantastic Four Universe", "title": "The Fantastic Four: First Steps"},

    # X-MEN / FOX UNIVERSE (Ranks 1 - 13)
    {"order": 72, "saga_rank": 1, "saga": "X-Men / Fox Universe", "title": "X-Men: First Class"},
    {"order": 73, "saga_rank": 2, "saga": "X-Men / Fox Universe", "title": "X-Men: Days of Future Past"},
    {"order": 74, "saga_rank": 3, "saga": "X-Men / Fox Universe", "title": "X-Men: Apocalypse"},
    {"order": 75, "saga_rank": 4, "saga": "X-Men / Fox Universe", "title": "Dark Phoenix"},
    {"order": 76, "saga_rank": 5, "saga": "X-Men / Fox Universe", "title": "X-Men"},
    {"order": 77, "saga_rank": 6, "saga": "X-Men / Fox Universe", "title": "X2: X-Men United"},
    {"order": 78, "saga_rank": 7, "saga": "X-Men / Fox Universe", "title": "X-Men: The Last Stand"},
    {"order": 79, "saga_rank": 8, "saga": "X-Men / Fox Universe", "title": "X-Men Origins: Wolverine"},
    {"order": 80, "saga_rank": 9, "saga": "X-Men / Fox Universe", "title": "The Wolverine"},
    {"order": 81, "saga_rank": 10, "saga": "X-Men / Fox Universe", "title": "Logan"},
    {"order": 82, "saga_rank": 11, "saga": "X-Men / Fox Universe", "title": "Deadpool"},
    {"order": 83, "saga_rank": 12, "saga": "X-Men / Fox Universe", "title": "Deadpool 2"},
    {"order": 84, "saga_rank": 13, "saga": "X-Men / Fox Universe", "title": "Deadpool & Wolverine"}
]


def _normalize_list_ranks(raw_list: list) -> list:
    """Recomputes sequential order (1..N) and per-saga rank (1..M) so inserting items stays accurate."""
    normalized = []
    saga_counters = {}
    for idx, entry in enumerate(raw_list, start=1):
        saga = entry["saga"]
        saga_counters[saga] = saga_counters.get(saga, 0) + 1
        normalized.append({
            "order": idx,
            "saga_rank": saga_counters[saga],
            "saga": saga,
            "title": entry["title"]
        })
    return normalized


def get_marvel_list() -> list:
    """Returns RAW_MARVEL_LIST with sequentially normalized order and saga_rank."""
    return _normalize_list_ranks(RAW_MARVEL_LIST)


async def sync_watch_order_to_db(remove_unlisted: bool = True) -> dict:
    """
    Syncs RAW_MARVEL_LIST positions to MongoDB without losing uploaded files/metadata.
    Matches existing documents by `title` so inserting or reordering items never overwrites
    another movie's files, fetches TMDB metadata for newly added titles, and optionally
    deletes stale documents not present in RAW_MARVEL_LIST.
    """
    synced_items = get_marvel_list()
    valid_titles = {item["title"] for item in synced_items}
    total_count = len(synced_items)

    existing_docs = await movies_col.find().to_list(length=1000)
    by_title = {}
    stale_ids = []

    for doc in existing_docs:
        title = doc.get("title")
        if title not in valid_titles:
            stale_ids.append(doc["_id"])
            continue
        if title in by_title:
            # Prefer keeping whichever duplicate has uploaded files
            prev = by_title[title]
            if not prev.get("files") and doc.get("files"):
                stale_ids.append(prev["_id"])
                by_title[title] = doc
            else:
                stale_ids.append(doc["_id"])
        else:
            by_title[title] = doc

    removed_count = 0
    if remove_unlisted and stale_ids:
        delete_result = await movies_col.delete_many({"_id": {"$in": stale_ids}})
        removed_count = getattr(delete_result, "deleted_count", 0) or 0

    update_ops = []
    new_items = []

    for item in synced_items:
        existing = by_title.get(item["title"])
        if existing:
            if (
                existing.get("watch_order") != item["order"]
                or existing.get("saga_rank") != item["saga_rank"]
                or existing.get("saga") != item["saga"]
            ):
                update_ops.append(
                    UpdateOne(
                        {"_id": existing["_id"]},
                        {
                            "$set": {
                                "watch_order": item["order"],
                                "saga_rank": item["saga_rank"],
                                "saga": item["saga"],
                                "title": item["title"],
                            }
                        },
                    )
                )
        else:
            new_items.append(item)

    if update_ops:
        await movies_col.bulk_write(update_ops, ordered=False)

    if new_items:
        new_docs = []
        async with aiohttp.ClientSession() as session:
            for item in new_items:
                tmdb_data = await fetch_tmdb_meta(session, item["title"])
                new_docs.append(build_movie_doc(item, tmdb_data))
        await movies_col.insert_many(new_docs)

    return {
        "total": total_count,
        "updated": len(update_ops),
        "upserted": len(new_items),
        "removed": removed_count,
    }


@Client.on_callback_query(filters.regex("^sync_watch_order$"))
async def sync_order_callback(client: Client, query: CallbackQuery):
    if hasattr(Config, "ADMIN_ID") and Config.ADMIN_ID and query.from_user.id != Config.ADMIN_ID:
        return
    await query.answer("Syncing watch order...", show_alert=False)
    try:
        await query.message.edit_text("<blockquote>🔄 <b>sʏɴᴄɪɴɢ ᴡᴀᴛᴄʜ ᴏʀᴅᴇʀ ᴡɪᴛʜ ᴍᴏɴɢᴏᴅʙ...</b></blockquote>")
    except MessageNotModified:
        pass

    stats = await sync_watch_order_to_db(remove_unlisted=True)
    buttons = InlineKeyboardMarkup([
        [InlineKeyboardButton(to_small_caps("🔄 sʏɴᴄ ᴀɢᴀɪɴ"), callback_data="sync_watch_order")],
        [InlineKeyboardButton(to_small_caps("📋 ᴡᴀᴛᴄʜ ᴏʀᴅᴇʀ ʟɪsᴛ"), callback_data="view_movie_list")],
        [InlineKeyboardButton(to_small_caps("🔙 ʙᴀᴄᴋ ᴛᴏ sᴇᴛᴛɪɴɢs"), callback_data="settings_menu")],
    ])
    try:
        await query.message.edit_text(
            f"<blockquote>✅ <b>ᴡᴀᴛᴄʜ ᴏʀᴅᴇʀ sʏɴᴄᴇᴅ!</b>\n\n"
            f"• Total Titles: <code>{stats['total']}</code>\n"
            f"• Updated Existing: <code>{stats['updated']}</code>\n"
            f"• Added / Upserted: <code>{stats['upserted']}</code>\n"
            f"• Removed Stale: <code>{stats['removed']}</code></blockquote>",
            reply_markup=buttons,
        )
    except MessageNotModified:
        pass


@Client.on_callback_query(filters.regex("^view_movie_list$"))
async def view_movie_list_callback(client: Client, query: CallbackQuery):
    if hasattr(Config, "ADMIN_ID") and Config.ADMIN_ID and query.from_user.id != Config.ADMIN_ID:
        return
    await query.answer("Checking watch order...", show_alert=False)
    try:
        await query.message.edit_text("<blockquote>⏳ <b>sʏɴᴄɪɴɢ & ᴄʜᴇᴄᴋɪɴɢ ᴜᴘʟᴏᴀᴅ sᴛᴀᴛᴜs...</b></blockquote>")
    except MessageNotModified:
        pass

    await sync_watch_order_to_db(remove_unlisted=True)
    synced_items = get_marvel_list()

    uploaded_movies = await movies_col.find(
        {"files": {"$exists": True, "$not": {"$size": 0}}},
        {"watch_order": 1, "title": 1},
    ).to_list(length=1000)

    uploaded_orders = {doc.get("watch_order") for doc in uploaded_movies if doc.get("watch_order") is not None}
    uploaded_titles = {doc.get("title") for doc in uploaded_movies if doc.get("title")}

    output_lines = [
        "🎬 <b>MARVEL COMPLETE WATCH ORDER</b>",
        "✔ = Available | ✘ = Pending Upload",
    ]

    current_saga = ""
    for item in synced_items:
        if item["saga"] != current_saga:
            current_saga = item["saga"]
            output_lines.append(f"\n📂 <b>{current_saga.upper()}</b>")

        is_available = (item["order"] in uploaded_orders) or (item["title"] in uploaded_titles)
        mark = "✔" if is_available else "✘"
        output_lines.append(f"{mark} <code>{item['saga_rank']}.</code> {item['title']}")

    nav_buttons = InlineKeyboardMarkup([
        [InlineKeyboardButton(to_small_caps("🔄 sʏɴᴄ ᴡᴀᴛᴄʜ ᴏʀᴅᴇʀ"), callback_data="sync_watch_order")],
        [InlineKeyboardButton(to_small_caps("🔙 ʙᴀᴄᴋ ᴛᴏ sᴇᴛᴛɪɴɢs"), callback_data="settings_menu")],
    ])

    output = "\n".join(output_lines)
    if len(output) > 4096:
        await query.message.delete()
        chunks = []
        current_chunk = ""
        for line in output_lines:
            candidate = f"{current_chunk}\n{line}" if current_chunk else line
            if len(candidate) > 4000:
                chunks.append(current_chunk)
                current_chunk = line
            else:
                current_chunk = candidate
        if current_chunk:
            chunks.append(current_chunk)

        for idx, chunk in enumerate(chunks):
            reply_markup = nav_buttons if idx == len(chunks) - 1 else None
            await client.send_message(query.message.chat.id, chunk, reply_markup=reply_markup)
    else:
        try:
            await query.message.edit_text(output, reply_markup=nav_buttons)
        except MessageNotModified:
            pass
