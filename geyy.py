import asyncio
import logging
import sqlite3
import aiohttp
from aiogram import (
    Bot, Dispatcher, Router, F
)
from aiogram.filters import Command
from aiogram.fsm.context import (
    FSMContext as FSM
)
from aiogram.fsm.state import (
    State, StatesGroup
)
from aiogram.fsm.storage.memory import (
    MemoryStorage as Mem
)
from aiogram.types import (
    Message as Msg,
    CallbackQuery as CQ,
    InlineKeyboardMarkup as IKM,
    InlineKeyboardButton as IKB,
    ReplyKeyboardMarkup as RKM,
    KeyboardButton as KB
)

TOKEN = (
    "8949918714:"
    "AAHHKxbz6V9Nykl"
    "-GQt40F18OnHYfNSn_hE"
)

CRYPTO = (
    "599114:"
    "AAnKY8GOYJPjKU2p"
    "9WfJiBWG8qMYaksaO7n"
)

ADM_ID = 5397360833

logging.basicConfig(
    level=logging.INFO
)
bot = Bot(token=TOKEN)
dp = Dispatcher(storage=Mem())
rt = Router()

class ST(StatesGroup):
    ph = State()
    cd = State()
    pr = State()
    ad = State()
    bn = State()
    tx = State()
    dp = State()

class Crypto:
    def __init__(self):
        self.u = (
            "https://pay.cryptobot"
            ".app/api/"
        )
        self.h = {
            "Crypto-Pay-API-Token":
            CRYPTO
        }

    async def inv(self, am):
        u = f"{self.u}createInvoice"
        p = {"asset": "USDT",
             "amount": str(am)}
        async with aiohttp.ClientSession() as s:
            async with s.post(
                u, headers=self.h, json=p
            ) as r:
                return await r.json()

    async def chk(self, am):
        u = f"{self.u}createCheck"
        p = {"asset": "USDT",
             "amount": str(am)}
        async with aiohttp.ClientSession() as s:
            async with s.post(
                u, headers=self.h, json=p
            ) as r:
                return await r.json()

api = Crypto()
def get_c():
    return sqlite3.connect("b.db")

def init():
    c = get_c()
    r = c.cursor()
    r.execute('''
        CREATE TABLE IF NOT EXISTS
        u (id INT PRIMARY KEY,
           name TEXT,
           bal REAL DEFAULT 0,
           cnt INT DEFAULT 0,
           ban INT DEFAULT 0)
    ''')
    r.execute('''
        CREATE TABLE IF NOT EXISTS
        a (id INT PRIMARY KEY)
    ''')
    r.execute('''
        CREATE TABLE IF NOT EXISTS
        s (k TEXT PRIMARY KEY,
           v REAL)
    ''')
    r.execute(
        "INSERT OR IGNORE INTO s "
        "(k,v) VALUES ('p',1.0)"
    )
    r.execute(
        "INSERT OR IGNORE INTO s "
        "(k,v) VALUES ('t',0.0)"
    )
    r.execute(
        "INSERT OR IGNORE INTO a "
        "(id) VALUES (?)", (ADM_ID,)
    )
    c.commit()
    c.close()

def is_a(uid):
    c = get_c()
    r = c.cursor()
    r.execute(
        "SELECT 1 FROM a WHERE id=?",
        (uid,)
    )
    res = r.fetchone()
    c.close()
    return res is not None

def is_b(uid):
    c = get_c()
    r = c.cursor()
    r.execute(
        "SELECT ban FROM u WHERE id=?",
        (uid,)
    )
    res = r.fetchone()
    c.close()
    return res and res[0] == 1

def get_s():
    c = get_c()
    r = c.cursor()
    r.execute(
        "SELECT v FROM s WHERE k='p'"
    )
    p = r.fetchone()
    r.execute(
        "SELECT v FROM s WHERE k='t'"
    )
    t = r.fetchone()
    c.close()
    vp = p[0] if p else 1.0
    vt = t[0] if t else 0.0
    return vp, vt

def main_kb(uid):
    b = [
        [KB(text="📱 Сдать аккаунт")],
        [KB(text="👤 Профиль"),
         KB(text="💰 Мой баланс")]
    ]
    if is_a(uid):
        b.append([KB(text="⚙️ Админка")])
    return RKM(
        keyboard=b, resize_keyboard=True
    )

def admin_kb():
    return IKM(inline_keyboard=[
        [IKB(text="💵 Изменить прайс",
             callback_data="ad_p")],
        [IKB(text="➕ Добавить админа",
             callback_data="ad_a")],
        [IKB(text="🚫 Заблокировать ID",
             callback_data="ad_b")],
        [IKB(text="📢 Сделать рассылку",
             callback_data="ad_r")],
        [IKB(text="🏦 Баланс казны",
             callback_data="ad_k")]
    ])
@rt.message(Command("start"))
async def start(m: Msg):
    uid = m.from_user.id
    if is_b(uid):
        return await m.answer("⛔ Вы заблокированы.")
    
    c = get_c()
    cur = c.cursor()
    cur.execute(
        "INSERT OR IGNORE INTO u "
        "(id, name) VALUES (?,?)",
        (uid, m.from_user.username)
    )
    c.commit()
    c.close()
    
    p, _ = get_s()
    name = m.from_user.first_name
    txt = (
        f"👋 Добро пожаловать, {name}!\n\n"
        f"💵 Актуальный прайс за аккаунт: {p}$\n\n"
        f"Выбирай нужный пункт в меню ниже:"
    )
    await m.answer(txt, reply_markup=main_kb(uid))

@rt.message(F.text == "💰 Мой баланс")
async def bal(m: Msg):
    uid = m.from_user.id
    if is_b(uid): return
    c = get_c()
    cur = c.cursor()
    cur.execute(
        "SELECT bal FROM u WHERE id=?",
        (uid,)
    )
    b = cur.fetchone()
    c.close()
    v = b[0] if b else 0.0
    await m.answer(f"💰 Ваш текущий баланс: {v}$")

@rt.message(F.text == "👤 Профиль")
async def prof(m: Msg):
    uid = m.from_user.id
    if is_b(uid): return
    c = get_c()
    cur = c.cursor()
    cur.execute(
        "SELECT bal, cnt FROM u WHERE id=?",
        (uid,)
    )
    r = cur.fetchone()
    c.close()
    
    b = r[0] if r else 0.0
    cnt = r[1] if r else 0
    un = m.from_user.username
    u = f"@{un}" if un else "Не установлен"
    
    txt = (
        f"👤 Ваш личный профиль:\n\n"
        f"🆔 ID: {uid}\n"
        f"👤 Юзернейм: {u}\n"
        f"💰 Баланс: {b}$\n"
        f"📊 Сдано аккаунтов: {cnt}"
    )
    k = IKM(inline_keyboard=[
        [IKB(text="💳 Вывод средств (Crypto Bot)",
             callback_data="u_out")]
    ])
    await m.answer(txt, reply_markup=k)
@rt.message(F.text == "📱 Сдать аккаунт")
async def submit(m: Msg, state: FSM = None):
    if state:
        await state.clear()
    await m.answer(
        "📱 Введите номер телефона РФ (11 цифр):\n"
        "Пример формата: 79991112233"
    )
    if state:
        await state.set_state(ST.ph)

@rt.message(ST.ph)
async def ph_in(m: Msg, state: FSM): # Заменили s на state
    ph = m.text.strip().replace("+", "").replace(" ", "")
    if (not ph.isdigit() or len(ph) != 11
            or not (ph.startswith("7") or
                    ph.startswith("8") or
                    ph.startswith("9"))):
        await m.answer("❌ Введите корректный номер РФ (11 цифр).")
        await state.clear() # Заменили s на state
        return

    p, _ = get_s()
    akb = IKM(inline_keyboard=[
        [IKB(text="🔑 Нужен код",
             callback_data=f"k_{m.from_user.id}_{ph}")]
    ])
    
    c = get_c()
    cur = c.cursor()
    cur.execute("SELECT id FROM a")
    admins = cur.fetchall()
    c.close()
    
    un = m.from_user.username
    usr = f"@{un}" if un else f"ID: {m.from_user.id}"
    for a in admins:
        try:
            await bot.send_message(
                a[0],
                f"📥 Поступил новый номер телефона!\n\n"
                f"👤 От: {usr}\n"
                f"📱 Номер: {ph}\n"
                f"💵 Текущий прайс: {p}$",
                reply_markup=akb
            )
        except: pass
        
    await m.answer("⏳ Номер передан администраторам. Ожидайте запрос кода.")
    await state.clear() # Заменили s на state

@rt.callback_query(F.data.startswith("k_"))
async def ask_c(call: CQ):
    if not is_a(call.from_user.id): return
    pt = call.data.split("_")
    uid = int(pt[1])
    ph = pt[2]
    
    try:
        ust = dp.fsm.resolve_context(bot, uid, uid)
        await ust.set_state(ST.cd)
        await ust.update_data(ph=ph)
        await bot.send_message(
            uid,
            "⚠️ Администратор запросил код доступа!\n"
            "💬 Пожалуйста, введите 4-значный код из СМС:"
        )
        await call.message.edit_text(
            f"📱 Номер {ph}: запрос кода успешно отправлен пользователю."
        )
    except Exception as e:
        await call.answer(f"Ошибка связи: {str(e)}", show_alert=True)

@rt.message(ST.cd)
async def cd_in(m: Msg, state: FSM):
    cd = m.text.strip()
    if not cd.isdigit() or len(cd) != 4:
        await m.answer("❌ Код должен состоять ровно из 4-х цифр.")
        await state.clear()
        return
        
    dt = await state.get_data()
    ph = dt.get("ph", "Неизвестно")
    uid = m.from_user.id
    
    # Кнопки для админа: Встал или Слёт
    verify_kb = IKM(inline_keyboard=[
        [IKB(text="✅ Встал", callback_data=f"v_vstan_{uid}_{ph}"),
         IKB(text="❌ Слёт", callback_data=f"v_slet_{uid}_{ph}")]
    ])
    
    c = get_c()
    cur = c.cursor()
    cur.execute("SELECT id FROM a")
    admins = cur.fetchall()
    c.close()
    
    un = m.from_user.username
    usr = f"@{un}" if un else f"ID: {uid}"
    for a in admins:
        try:
            await bot.send_message(
                a[0],
                f"🔑 **Пришел СМС-код от пользователя!**\n\n"
                f"👤 Юзер: {usr}\n"
                f"📱 Номер: {ph}\n"
                f"🔐 КОД: `{cd}`\n\n"
                f"Выберите результат проверки аккаунта:",
                parse_mode="Markdown",
                reply_markup=verify_kb
            )
        except: pass
        
    await m.answer("⏳ Код успешно передан администратору на проверку. Ожидайте.")
    await state.clear()
@rt.callback_query(F.data.startswith("v_"))
async def process_admin_decision(call: CQ):
    if not is_a(call.from_user.id): return
    pt = call.data.split("_")
    action = pt[1] # vstan или slet
    user_id = int(pt[2])
    ph = pt[3]
    
    p, _ = get_s()
    
    if action == "vstan":
        c = get_c()
        cur = c.cursor()
        # Начисляем прайс только при нажатии "Встал"
        cur.execute(
            "UPDATE u SET bal = bal + ?, cnt = cnt + 1 WHERE id = ?",
            (p, user_id)
        )
        c.commit()
        c.close()
        
        try:
            await bot.send_message(
                user_id, 
                f"✅ **Ваш аккаунт по номеру {ph} успешно принят!**\n"
                f"💰 На ваш баланс зачислено: {p}$",
                parse_mode="Markdown"
            )
        except: pass
        await call.message.edit_text(f"📱 Номер {ph}: статус установлен [✅ ВСТАЛ]. Баланс {p}$ зачислен юзеру.")
        
    elif action == "slet":
        try:
            await bot.send_message(
                user_id, 
                f"❌ **Проверка аккаунта по номеру {ph} завершена.**\n"
                f"К сожалению, аккаунт ушел в слёт. Выплата не начислена.",
                parse_mode="Markdown"
            )
        except: pass
        await call.message.edit_text(f"📱 Номер {ph}: статус установлен [❌ СЛЁТ]. Выплата отменена.")
        
    await call.answer()


@rt.callback_query(F.data == "u_out")
async def withdraw(call: CQ):
    uid = call.from_user.id
    if is_b(uid): return
    c = get_c()
    cur = c.cursor()
    cur.execute(
        "SELECT bal FROM u WHERE id=?",
        (uid,)
    )
    res = cur.fetchone()
    b = res[0] if res else 0.0
    p, t = get_s()
    
    if b <= 0:
        c.close()
        return await call.answer("❌ У вас 0$ на балансе.", show_alert=True)
    if t < b:
        c.close()
        return await call.answer("❌ В казне недостаточно средств.", show_alert=True)
        
    cur.execute(
        "UPDATE u SET bal=0.0 WHERE id=?",
        (uid,)
    )
    cur.execute(
        "UPDATE s SET v=v-? WHERE k='t'",
        (b,)
    )
    c.commit()
    c.close()
    
    await call.message.edit_text("⏳ Создаем ваш Crypto Bot чек...")
    res_api = await api.chk(b)
    
    if res_api.get("ok"):
        url = res_api["result"]["bot_check_url"]
        await call.message.answer(
            f"✅ Вывод выполнен!\n💸 Сумма: {b} USDT\n\n🔗 {url}"
        )
    else:
        c = get_c()
        cur = c.cursor()
        cur.execute(
            "UPDATE u SET bal=bal+? WHERE id=?",
            (b, uid)
        )
        cur.execute(
            "UPDATE s SET v=v+? WHERE k='t'",
            (b,)
        )
        c.commit()
        c.close()
        await call.message.answer("❌ Ошибка платежной системы. Возврат.")
@rt.message(F.text == "⚙️ Админка")
async def adm(m: Msg):
    if not is_a(m.from_user.id): return
    p, t = get_s()
    await m.answer(
        f"⚙️ Панель управления проектом:\n\n"
        f"💵 Текущая выплата за номер: {p}$\n"
        f"🏦 Доступная казна бота: {t} USDT",
        reply_markup=admin_kb()
    )
@rt.callback_query(F.data == "ad_p")
async def ad_p(call: CQ, state: FSM = None):
    if not is_a(call.from_user.id): return
    await call.message.answer("⌨️ Введите новый прайс за аккаунт (число):")
    if state:
        await state.set_state(ST.pr)
    await call.answer()


@rt.message(ST.pr)
async def set_p(m: Msg, state: FSM): # Заменили s на state
    if not is_a(m.from_user.id): return
    try:
        val = float(m.text.replace(",", "."))
        c = get_c()
        cur = c.cursor()
        cur.execute(
            "UPDATE s SET v=? WHERE k='p'",
            (val,)
        )
        c.commit()
        c.close()
        await m.answer(f"✅ Прайс обновлен: {val}$")
        await state.clear() # Заменили s на state
    except:
        await m.answer("❌ Введите числовое значение.")

@rt.callback_query(F.data == "ad_a")
async def ad_a(call: CQ, state: FSM = None):
    if not is_a(call.from_user.id): return
    await call.message.answer("⌨️ Введите Telegram ID нового админа:")
    if state:
        await state.set_state(ST.ad)
    await call.answer()

@rt.message(ST.ad)
async def set_a(m: Msg, state: FSM): # Заменили s на state
    if not is_a(m.from_user.id): return
    if not m.text.isdigit():
        return await m.answer("❌ Только цифры!")
    c = get_c()
    cur = c.cursor()
    cur.execute(
        "INSERT OR IGNORE INTO a (id) VALUES (?)",
        (int(m.text),)
    )
    c.commit()
    c.close()
    await m.answer(f"✅ Админ {m.text} добавлен.")
    await state.clear() # Заменили s на state

@rt.callback_query(F.data == "ad_b")
async def ad_b(call: CQ, state: FSM = None):
    if not is_a(call.from_user.id): return
    await call.message.answer("⌨️ Введите Telegram ID для бана:")
    if state:
        await state.set_state(ST.bn)
    await call.answer()

@rt.message(ST.bn)
async def set_b(m: Msg, state: FSM): # Заменили s на state
    if not is_a(m.from_user.id): return
    if not m.text.isdigit():
        return await m.answer("❌ Только цифры.")
    tid = int(m.text)
    c = get_c()
    cur = c.cursor()
    cur.execute(
        "INSERT OR IGNORE INTO u (id, ban) VALUES (?, 1)"
    )
    cur.execute(
        "UPDATE u SET ban=1 WHERE id=?",
        (tid,)
    )
    c.commit()
    c.close()
    await m.answer(f"✅ Пользователь {tid} заблокирован.")
    await state.clear() # Заменили s на state

@rt.callback_query(F.data == "ad_r")
async def ad_r(call: CQ, state: FSM = None):
    if not is_a(call.from_user.id): return
    await call.message.answer("⌨️ Введите рекламное сообщение для рассылки:")
    if state:
        await state.set_state(ST.tx)
    await call.answer()
@rt.message(ST.tx)
async def set_r(m: Msg, state: FSM): # Заменили s на state
    if not is_a(m.from_user.id): return
    txt = m.text
    c = get_c()
    cur = c.cursor()
    cur.execute(
        "SELECT id FROM u WHERE ban=0"
    )
    users = cur.fetchall()
    c.close()
    
    await m.answer("📢 Рассылка запущена...")
    for u in users:
        try:
            await bot.send_message(u[0], txt)
            await asyncio.sleep(0.05)
        except: pass
    await m.answer("✅ Рассылка завершена.")
    await state.clear() # Заменили s на state


@rt.callback_query(F.data == "ad_k")
async def ad_k(call: CQ, state: FSM = None):
    if not is_a(call.from_user.id): return
    await call.message.answer("⌨️ Введите сумму в USDT:")
    if state:
        await state.set_state(ST.dp)
    await call.answer()


@rt.message(ST.dp)
async def set_k(m: Msg, state: FSM):
    if not is_a(m.from_user.id): return
    try:
        am = float(m.text.replace(",", "."))
        await m.answer("⏳ Связываюсь с сервером Crypto Bot, подождите...")
        
        # Переписанный вызов инвойса напрямую
        res = await api.inv(am)
        if res and res.get("ok"):
            url = res["result"]["bot_invoice_url"]
            iid = res["result"]["invoice_id"]
            k = IKM(inline_keyboard=[
                [IKB(text="💳 Перейти к оплате", url=url)],
                [IKB(text="✅ Проверить оплату",
                     callback_data=f"c_{iid}_{am}")]
            ])
            await m.answer(
                f"🧾 Сгенерирован счет на сумму **{am} USDT**.\n"
                f"Оплатите инвойс в приложении и нажмите кнопку проверки:",
                parse_mode="Markdown",
                reply_markup=k
            )
        else:
            await m.answer("❌ Ошибка платежной системы. Проверьте ваш токен Crypto Pay в настройках.")
        await state.clear()
    except Exception as e:
        await m.answer(f"❌ Ошибка: Введите корректное число. (Тех. инфо: {str(e)})")
        await state.clear()

@rt.callback_query(F.data.startswith("c_"))
async def check_p(call: CQ):
    if not is_a(call.from_user.id): return
    pt = call.data.split("_")
    iid = pt[1]
    am = float(pt[2])
    
    u = "https://cryptobot.app"
    p = {"invoice_ids": str(iid)}
    
    async with aiohttp.ClientSession() as s:
        async with s.post(
            u, headers={"Crypto-Pay-API-Token": CRYPTO}, json=p
        ) as r:
            res = await r.json()
            
    if res.get("ok") and res["result"]["items"]:
        st = res["result"]["items"][0].get("status")
        if st == "paid":
            c = get_c()
            cur = c.cursor()
            cur.execute(
                "UPDATE s SET v=v+? WHERE k='t'", (am,)
            )
            c.commit()
            c.close()
            await call.message.edit_text(f"✅ Казна пополнена на +{am} USDT!")
        else:
            await call.answer("❌ Еще не оплачено.", show_alert=True)
    else:
        await call.answer("❌ Ошибка проверки.", show_alert=True)

async def main():
    init()
    await bot.delete_webhook(drop_pending_updates=True)
    dp.include_router(rt)
    print("Бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
