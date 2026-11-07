import logging
from nextcord.ext import commands, tasks
from nextcord.http import Route

log = logging.getLogger(__name__)

class SyncEntitlements(commands.Cog):
  def __init__(self, bot: commands.Bot):
    self.bot = bot
    self.sync_entitlements.start()

  def cog_unload(self):
    self.sync_entitlements.cancel()

  @tasks.loop(hours=6)
  async def sync_entitlements(self):
    app_id = self.bot.application_id
    if not app_id:
      log.warning("application_id unknown, entitlement sync skipped")
      return

    em = self.bot.get_cog("EntitlementManager")
    if not em:
      log.warning("EntitlementManager not loaded, entitlement sync skipped")
      return

    try:
      after = None
      while True:
        params = {"limit": 100}
        if after:
          params["after"] = after
        route = Route("GET", "/applications/{application_id}/entitlements", application_id=app_id)
        batch = await self.bot.http.request(route, params=params)
        for e in batch:
          await em.upsert(e)
        if len(batch) < 100:
          break
        after = max(int(e["id"]) for e in batch)
    except Exception:
      log.exception("Entitlement sync failed")

  @sync_entitlements.before_loop
  async def before_sync(self):
    await self.bot.wait_until_ready()

def setup(bot: commands.Bot):
  bot.add_cog(SyncEntitlements(bot))