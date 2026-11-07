import asyncio
import logging
from datetime import datetime
from nextcord.ext import commands

log = logging.getLogger(__name__)

def parse_ts(value):
  if not value:
    return None
  return datetime.fromisoformat(value.replace("Z", "+00:00"))

def to_int(value):
  return int(value) if value else None

class EntitlementManager(commands.Cog):
  def __init__(self, bot: commands.Bot):
    self.bot = bot

  async def get_dm(self):
    for _ in range(30):
      dm = self.bot.get_cog("DataManager")
      if dm:
        return dm
      await asyncio.sleep(1)
    return None

  async def upsert(self, e, deleted=False):
    dm = await self.get_dm()
    if dm is None:
      log.error("DataManager unavailable, entitlement %s dropped", e.get("id"))
      return

    user_id = to_int(e.get("user_id"))
    guild_id = to_int(e.get("guild_id"))
    keys = {"id": int(e["id"])}
    fields = {
      "ends_at": parse_ts(e.get("ends_at")),
      "consumed": bool(e.get("consumed", False)),
      "deleted": deleted or bool(e.get("deleted", False)),
    }
    data = {
      "sku_id": int(e["sku_id"]),
      "user_id": user_id,
      "guild_id": guild_id,
      "type": e["type"],
      "starts_at": parse_ts(e.get("starts_at")),
      **fields,
    }

    try:
      await dm.set_fields("entitlements", keys, fields, ttl_seconds=600, guild=guild_id, user=user_id)
      await dm.insert_row("entitlements", keys, data, ttl_seconds=600)
    except Exception:
      log.exception("Failed to store entitlement %s", e.get("id"))

def setup(bot: commands.Bot):
  bot.add_cog(EntitlementManager(bot))