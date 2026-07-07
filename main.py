import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F


TOKEN = "bot_token_here"


logging.basicConfig(level=logging.INFO)


bot = Bot(token=TOKEN)
dp = Dispatcher()


# Welcoming New Members
@dp.message(F.new_chat_members)
async def welcome_guest(message: types.Message):
    for user in message.new_chat_members:
        if user.id == (await bot.get_me()).id:
            continue
        await message.answer(
            f"Вітаємо у Таверні, {user.first_name}! 🕯\n"
            "Присідай коло багаття, але спершу зазирни у правила в закріпі."
        )


@dp.chat_member()
async def welcome_updated(event: types.ChatMemberUpdated):
    if event.new_chat_member.status == "member":
        await bot.send_message(
            event.chat.id,
            f"Вітаємо у Таверні, {event.new_chat_member.user.first_name}! 🕯\n"
            "Присідай коло багаття, але спершу зазирни у правила в закріпі."
        )


# Whitelist
WHITELIST  = ["artstation.com", "behance.net", "deviantart.com", "pinterest.com"]

# Removing Links Posted by Non-Admins
@dp.message(F.text | F.caption)
async def smart_filter(message: types.Message):
    content = message.text or message.caption or ""
    # Search in text and in content
    found_links = []
    # Verification in plain text
    link_indicators = ["http", "https", "www.", ".com", ".net", ".org", ".ua", ".ru", ".io"]


    if any(indicator in content.lower() for indicator in link_indicators):
        found_links.append(content.lower())


    # Checking for Embedded Links
    entities = message.entities or message.caption_entities


    if entities:
        for entity in entities:
            if entity.type == "url":
                found_links.append(content[entity.offset:entity.offset+entity.length].lower())
            elif entity.type == "text_link":
                found_links.append(entity.url.lower())


    if found_links:      
        # Checking a User's Status
        chat_member = await bot.get_chat_member(message.chat.id, message.from_user.id)
        if chat_member.status in ["administrator", "creator"]:
            return
        

        is_allowed = False
        for link in found_links:
            if any(allowed in link for allowed in WHITELIST):
                is_allowed = True
                break


        if not is_allowed:
            try: 
                await message.delete()
                await message.answer(f'Охоронець підходить до тебе й вириває дивний сувій з твоїх рук, -"Стривай, {message.from_user.first_name}! Проносити неперевірені сувої у Таверну заборонено!"')
            except Exception as e:
                print(f"Не вдалося видалити: {e}")


async def main(): 
    print("--- Охоронець вийшов на зміну! ---")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот вимкнений")