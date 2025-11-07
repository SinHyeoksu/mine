import re
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# 감시할 채널 ID
TARGET_CHANNEL_ID = 1436370409066070027  # <- 네 채널 ID

MAX_PRICES = {
    "투시": 399,
    "저항": 453,
    "치유": 472,
    "호흡": 526,
    "성급": 637,
    "반감": 493,
    "경험": 2429,  # 최고가 기준은 남겨둬도 출력은 제외됨
}

LINE_PATTERN = re.compile(
    r"\[룬\s*ㅣ\s*(?P<name>.+?)\]\s*\|\s*(?P<old>\d+)\s*→\s*(?P<new>\d+)"
)

def build_result_lines(text: str):
    lines = []
    for m in LINE_PATTERN.finditer(text):
        name = m.group("name").strip()

        # ⚠️ 경험룬은 계산/출력 제외
        if name == "경험":
            continue

        new_price = int(m.group("new"))
        max_price = MAX_PRICES.get(name)
        if max_price is None:
            lines.append(f"⚪ {name}룬: 최고가 정보 없음 (현재 {new_price})")
            continue

        diff = max_price - new_price
        if diff == 0:
            lines.append(f"🌕 {name}룬: 현재 {new_price} → [★] 최고점! 연금 숨통 트인다!!")
        elif diff > 5:
            lines.append(f"🌑 {name}룬: 현재 {new_price} → [-{diff}] 연금 죽는다..ㅠㅠ")
        elif diff < 5:
            lines.append(f"🌓 {name}룬: 현재 {new_price} → [-{diff}] 이정도면 괜찮다~")
    return lines

@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")

@bot.event
async def on_message(message: discord.Message):
    if message.author == bot.user:
        return

    if message.channel.id != TARGET_CHANNEL_ID:
        await bot.process_commands(message)
        return

    texts = []
    if message.content:
        texts.append(message.content)
    for emb in message.embeds:
        if emb.description:
            texts.append(emb.description)
        if emb.title:
            texts.append(emb.title)
        for f in emb.fields:
            texts.append(f"{f.name} {f.value}")

    result_lines = []
    for t in texts:
        if "[룬 ㅣ" in t:
            result_lines.extend(build_result_lines(t))

    if result_lines:
        await message.channel.send("** -룬 시세 차이 계산 결과- **\n" + "\n".join(result_lines))

    await bot.process_commands(message)

bot.run("test")
