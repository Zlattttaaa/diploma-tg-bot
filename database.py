# ==============================
#  Инициализация базы данных
# ==============================

import sqlite3

conn   = sqlite3.connect("shop.db", check_same_thread=False)
cursor = conn.cursor()

# ---------- Таблицы ----------

cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    category    TEXT    NOT NULL,
    name        TEXT    NOT NULL,
    price       REAL    NOT NULL,
    photo       TEXT,
    description TEXT,
    usage       TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS cart (
    user_id INTEGER,
    prod_id INTEGER,
    qty     INTEGER DEFAULT 1,
    PRIMARY KEY (user_id, prod_id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id        INTEGER,
    prod_id        INTEGER,
    qty            INTEGER,
    full_name      TEXT,
    phone          TEXT,
    country        TEXT,
    city           TEXT,
    address        TEXT,
    payment_method TEXT,
    status         TEXT DEFAULT 'pending'
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS support_tickets (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER,
    username   TEXT,
    message    TEXT,
    status     TEXT DEFAULT 'open',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()

# ---------- Начальные данные ----------

def seed_data():
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] > 0:
        return

    products = [
        # ── Ноутбуки (6) ──
        ("Ноутбуки", "Lenovo IdeaPad 1 15ALC7", 20000, "",
         "Ультрабук для роботи та навчання, AMD Ryzen 5, 8Gb RAM, 512Gb SSD",
         "Документи, серфінг, відео, онлайн-заняття."),
        ("Ноутбуки", "Lenovo LOQ 15IRH8", 50000, "",
         "Ігровий ноутбук, Intel Core i5-13420H, RTX 4060 8Gb, 144Hz",
         "Ігри на високих налаштуваннях, стрімінг, 3D-моделювання."),
        ("Ноутбуки", "ASUS VivoBook 15 X1504", 18500, "",
         "Тонкий ноутбук, Intel Core i3-1215U, 8Gb RAM, 256Gb SSD",
         "Навчання, офіс, робота в дорозі."),
        ("Ноутбуки", "Acer Nitro 5 AN515", 46000, "",
         "Ігровий ноутбук, Ryzen 7 6800H, RTX 3050 Ti, 144Hz IPS",
         "Ігри, графіка, програмування."),
        ("Ноутбуки", "HP Pavilion 15-eg2", 24000, "",
         "Стильний ноутбук, Intel Core i5 12-го покоління, Full HD IPS",
         "Офіс, мультимедіа, легка графіка."),
        ("Ноутбуки", "Dell Inspiron 15 3520", 22000, "",
         "Надійний ноутбук для повсякденних завдань, Core i5-1235U, 16Gb",
         "Робота, навчання, відеодзвінки, подорожі."),

        # ── ПК (6) ──
        ("ПК", "Expert PC Business B0158", 13000, "",
         "Офісний системний блок, Intel Core i3, 8Gb RAM, 240Gb SSD",
         "Документи, браузер, 1С, віддалена робота."),
        ("ПК", "QUBE QB Gaming", 28000, "",
         "Ігровий ПК, AMD Ryzen 5 5600, RX 6600 8Gb, 16Gb DDR4",
         "Ігри, рендеринг, монтаж відео."),
        ("ПК", "Vinga Advanced A2267", 17500, "",
         "Домашній ПК, Intel Core i5-12400, 16Gb, 512Gb SSD",
         "Багатозадачність, навчання, офіс."),
        ("ПК", "Dream Machines RX580", 35000, "",
         "Потужний ПК для контент-мейкерів, Ryzen 9, RX 580 8Gb, 32Gb",
         "Монтаж 4K, стрімінг, ігри на ultra."),
        ("ПК", "Artline Gaming X43", 21000, "",
         "Ігровий ПК початкового рівня, Core i5, GTX 1660 Super, 16Gb",
         "Ігри на середніх/високих, багатозадачність."),
        ("ПК", "IT-Blok Home Office", 10500, "",
         "Бюджетний домашній ПК, Intel Celeron, 8Gb, 128Gb SSD",
         "Інтернет, документи, навчання дітей."),

        # ── Мониторы (6) ──
        ("Монітори", "LG UltraWide 29WP500-B 29\"", 9500, "",
         "Ультраширокий IPS монітор 2560×1080, 75Hz, AMD FreeSync",
         "Робота з таблицями, мультизадачність, кіно."),
        ("Монітори", "Samsung Odyssey G5 27\" 165Hz", 13500, "",
         "Вигнутий ігровий монітор QHD 2560×1440, 165Hz, 1ms",
         "Ігри, професійна робота з графікою."),
        ("Монітори", "ASUS ProArt PA278QV 27\"", 16000, "",
         "Професійний IPS монітор 2K, 100% sRGB, калібрований",
         "Дизайн, фото та відеообробка, CAD."),
        ("Монітори", "BenQ GW2480 24\" IPS", 6800, "",
         "Офісний монітор Full HD 1920×1080, IPS, антивідблиск",
         "Офіс, навчання, повсякденне використання."),
        ("Монітори", "AOC 24G2SP 24\" 165Hz", 7900, "",
         "Ігровий монітор IPS, 165Hz, 1ms, AMD FreeSync Premium",
         "Ігри, навчання, мультимедіа."),
        ("Монітори", "Philips 275E2FAE 27\" 4K", 12000, "",
         "4K UHD монітор 3840×2160, IPS, USB-C, вбудовані колонки",
         "Робота з фото/відео, дизайн, офіс."),

        # ── Комплектующие (6) ──
        ("Комплектуючі", "MSI GeForce RTX 3050 8Gb", 12500, "",
         "Відеокарту середнього класу, GDDR6, DirectX 12",
         "Ігри на високих налаштуваннях, нейромережі."),
        ("Комплектуючі", "Gigabyte RX 6700 XT 12Gb", 18000, "",
         "Топова відеокарта для 1440p, GDDR6, Ray Tracing",
         "AAA-ігри, VR, рендеринг."),
        ("Комплектуючі", "Kingston DDR4 16Gb 3200MHz", 2200, "",
         "Оперативна пам'ять для ПК, CL16, сумісна з Intel/AMD",
         "Апгрейд будь-якого ПК або ноутбука."),
        ("Комплектуючі", "Samsung SSD 970 EVO Plus 1Tb", 3800, "",
         "Швидкий NVMe M.2 SSD, 3500 МБ/с читання, 5 років гарантії",
         "Системний диск, прискорення завантаження Windows/Linux."),
        ("Комплектуючі", "Cooler Master Hyper 212 Black", 1400, "",
         "Процесорний кулер, 4 теплові трубки, 120mm PWM вентилятор",
         "Охолодження Intel LGA1700 / AMD AM5/AM4."),
        ("Комплектуючі", "be quiet! Pure Power 11 600W", 3200, "",
         "Блок живлення 80+ Gold, напівмодульний, тихий вентилятор",
         "Надійне харчування для ігрових та офісних ПК."),

        # ── Периферия (6) ──
        ("Периферія", "Logitech MX Keys Mini", 3200, "",
         "Бездротова компактна клавіатура, Bluetooth, підсвічування",
         "Офіс, програмування, робота вдома та в дорозі."),
        ("Периферія", "Logitech G502 X Plus", 4100, "",
         "Бездротова ігрова миша, HERO 25K сенсор, RGB, 89г",
         "Ігри, точна робота, дизайн."),
        ("Периферія", "HyperX Cloud II Wireless", 5500, "",
         "Бездротові ігрові навушники, 7.1 surround, 30год роботи",
         "Ігри, стрімінг, онлайн-зустрічі."),
        ("Периферія", "SanDisk Ultra 128Gb microSDXC", 890, "",
         "Карта пам'яті Class 10 UHS-I, до 140 МБ/с читання",
         "Смартфони, планшети, екшн-камери, Switch."),
        ("Периферія", "Razer BlackWidow V3 TKL", 3800, "",
         "Механічна ігрова клавіатура, Razer Green, RGB, без нампаду",
         "Ігри, програмування, введення тексту."),
        ("Периферія", "Jabra Evolve2 55 Wireless", 7200, "",
         "Професійні навушники з ANC, Bluetooth, сертифікат Teams",
         "Офіс, віддалена робота, конференц-дзвінки."),

        # ── Смартфоны (6) ──
        ("Смартфони", "Samsung Galaxy A55 5G 8/256Gb", 14500, "",
         "Флагманський середній клас, AMOLED 120Hz, IP67, 50Мп камера",
         "Фото, соцмережі, ігри, повсякденне використання."),
        ("Смартфоні", "Xiaomi Redmi Note 13 Pro 8/256Gb", 11000, "",
         "Потужний смартфон, AMOLED 120Hz, камера 200 Мп, 67W заряджання",
         "Фото, відео, ігри, онлайн-навчання."),
        ("Смартфони", "Apple iPhone 15 128Gb", 38000, "",
         "Флагман Apple, чіп A16 Bionic, Dynamic Island, USB-C",
         "Преміум-сегмент, фото, відео, екосистема Apple."),
        ("Смартфони", "Motorola Edge 40 Neo 12/256Gb", 10500, "",
         "Тонкий смартфон, pOLED 144Hz, IP68, 68W зарядка",
         "Мультимедіа, ігри, стиль."),
        ("Смартфони", "Google Pixel 8a 8/128Gb", 22000, "",
         "Смартфон з найкращою камерою в класі, Google AI, 7 років оновлень",
         "Фото, AI-функції, чистий Android."),
        ("Смартфони", "Realme 12 Pro+ 5G 8/256Gb", 12800, "",
         "Смартфон із перископною камерою Sony, AMOLED 120Hz, 67W",
         "Зум-фото, ігри, повсякденне використання.")
         ,

        # ── Планшеты (6) ──
        ("Планшети", "Samsung Galaxy Tab A9+ 8/128Gb", 12000, "",
         "Планшет 11\", IPS 90Hz, Snapdragon 695, 4 динаміка AKG",
         "Навчання, читання, відео, легкі ігри."),
        ("Планшети", "Xiaomi Redmi Pad SE 8/256Gb", 8500, "",
         "Доступний планшет 11\", IPS 90Hz, Snapdragon 680, 8650 мАч",
         "Онлайн-заняття, кіно, книги."),
        ("Планшети", "Lenovo Tab P12 Pro 8/256Gb", 22000, "",
         "Професійний планшет 12.6\" AMOLED, Snapdragon 870, стілус",
         "Дизайн, презентації, робота з документами."),
        ("Планшети", "Apple iPad 10 64Gb Wi-Fi", 19500, "",
         "iPad 10-го покоління, 10.9\" Liquid Retina, чип A14 Bionic",
         "Навчання, малювання, медіа, робота в екосистемі Apple."),
        ("Планшети", "Huawei MatePad 11.5\" 8/128Gb", 14000, "",
         "Планшет з IPS 120Hz, HarmonyOS, підтримка стілусу M-Pencil",
         "Нотатки, малювання, навчання, офіс."),
        ("Планшети", "Oscal Pad 18 8/256Gb", 7200, "",
         "Бюджетний планшет 10.36\", Android 13, 8800 мАч, 4G LTE",
         "Базові завдання, читання, відео, дзвінки через SIM."),
    ]

    cursor.executemany("""
        INSERT INTO products(category, name, price, photo, description, usage)
        VALUES (?, ?, ?, ?, ?, ?)
    """, products)
    conn.commit()
    print("[DB] Товары добавлены.")

seed_data()