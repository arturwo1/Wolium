import asyncio
import json
import logging
from nextcord.ext import commands

log = logging.getLogger(__name__)

class OnSocketRawReceive(commands.Cog):
  def __init__(self, bot: commands.Bot):
    self.bot = bot

  async def get_em(self):
    for _ in range(30):
      em = self.bot.get_cog("EntitlementManager")
      if em:
        return em
      await asyncio.sleep(1)
    return None

  @commands.Cog.listener()
  async def on_socket_raw_receive(self, msg):
    if not isinstance(msg, str) or '"ENTITLEMENT_' not in msg:
      return

    payload = json.loads(msg)
    event = payload.get("t")
    data = payload.get("d")

    em = await self.get_em()
    if em is None:
      log.error("EntitlementManager unavailable, entitlement %s dropped", data.get("id"))
      return

    if event in ("ENTITLEMENT_CREATE", "ENTITLEMENT_UPDATE"):
      await em.upsert(data)
    elif event == "ENTITLEMENT_DELETE":
      await em.upsert(data, deleted=True)

def setup(bot: commands.Bot):
  bot.add_cog(OnSocketRawReceive(bot))