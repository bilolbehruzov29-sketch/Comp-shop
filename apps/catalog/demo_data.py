"""Demo catalog: real hardware models with realistic specs and prices in TJS.

Used by ``python manage.py seed_demo``. Texts are provided in Tajik,
Russian and English.
"""

CITIES = [
    # name_tg, name_ru, name_en, region, cost, days
    ("Душанбе", "Душанбе", "Dushanbe", "dushanbe", 30, "1"),
    ("Рӯдакӣ", "Рудаки", "Rudaki", "rrs", 40, "1"),
    ("Ваҳдат", "Вахдат", "Vahdat", "rrs", 50, "1-2"),
    ("Ҳисор", "Гиссар", "Hisor", "rrs", 50, "1-2"),
    ("Турсунзода", "Турсунзаде", "Tursunzoda", "rrs", 70, "1-2"),
    ("Норак", "Нурек", "Norak", "khatlon", 80, "2"),
    ("Бохтар", "Бохтар", "Bokhtar", "khatlon", 90, "2"),
    ("Данғара", "Дангара", "Danghara", "khatlon", 90, "2"),
    ("Кӯлоб", "Куляб", "Kulob", "khatlon", 100, "2"),
    ("Хуҷанд", "Худжанд", "Khujand", "sughd", 120, "2-3"),
    ("Истаравшан", "Истаравшан", "Istaravshan", "sughd", 110, "2-3"),
    ("Конибодом", "Канибадам", "Konibodom", "sughd", 130, "2-3"),
    ("Исфара", "Исфара", "Isfara", "sughd", 130, "3"),
    ("Панҷакент", "Пенджикент", "Panjakent", "sughd", 140, "3"),
    ("Хоруғ", "Хорог", "Khorog", "gbao", 200, "3-5"),
]

CATEGORIES = [
    # slug, kind, group, icon, tg, ru, en
    ("cpu", "cpu", "components", "cpu", "Протсессорҳо", "Процессоры", "Processors"),
    ("gpu", "gpu", "components", "gpu-card", "Видеокартаҳо", "Видеокарты", "Graphics cards"),
    ("motherboards", "motherboard", "components", "motherboard", "Платаҳои асосӣ", "Материнские платы",
     "Motherboards"),
    ("ram", "ram", "components", "memory", "Хотираи оперативӣ", "Оперативная память", "Memory (RAM)"),
    ("ssd", "ssd", "components", "device-ssd", "SSD", "SSD накопители", "SSD drives"),
    ("hdd", "hdd", "components", "device-hdd", "HDD", "Жёсткие диски HDD", "Hard drives"),
    ("psu", "psu", "components", "lightning-charge", "Блокҳои барқ", "Блоки питания", "Power supplies"),
    ("cases", "case", "components", "pc", "Корпусҳо", "Корпуса", "Cases"),
    ("cooling", "cooler", "components", "fan", "Системаҳои хунуккунӣ", "Системы охлаждения", "Cooling"),
    ("monitors", "monitor", "components", "display", "Мониторҳо", "Мониторы", "Monitors"),
    ("keyboards", "keyboard", "components", "keyboard", "Клавиатураҳо", "Клавиатуры", "Keyboards"),
    ("mice", "mouse", "components", "mouse2", "Мушҳо", "Мыши", "Mice"),
    ("gaming-pc", "gaming_pc", "ready", "pc-display", "Компютерҳои бозӣ", "Игровые компьютеры", "Gaming PCs"),
    ("office-pc", "office_pc", "ready", "pc-display-horizontal", "Компютерҳои офисӣ", "Офисные компьютеры",
     "Office PCs"),
    ("laptops", "laptop", "ready", "laptop", "Ноутбукҳо", "Ноутбуки", "Laptops"),
    ("gaming-laptops", "gaming_laptop", "ready", "laptop-fill", "Ноутбукҳои бозӣ", "Игровые ноутбуки",
     "Gaming laptops"),
    ("workstations", "workstation", "ready", "pc-horizontal", "Истгоҳҳои корӣ", "Рабочие станции",
     "Workstations"),
]

CATEGORY_DESCRIPTIONS = {
    "cpu": ("Протсессорҳои AMD Ryzen ва Intel Core барои бозӣ, кор ва эҷодкорӣ.",
            "Процессоры AMD Ryzen и Intel Core для игр, работы и творчества.",
            "AMD Ryzen and Intel Core processors for gaming, work and content creation."),
    "gpu": ("Видеокартаҳои NVIDIA GeForce RTX ва AMD Radeon барои бозиҳо дар 1080p то 4K.",
            "Видеокарты NVIDIA GeForce RTX и AMD Radeon для игр от 1080p до 4K.",
            "NVIDIA GeForce RTX and AMD Radeon graphics cards for 1080p to 4K gaming."),
    "motherboard": ("Платаҳои асосӣ бо сокетҳои AM4, AM5 ва LGA1700.",
                    "Материнские платы с сокетами AM4, AM5 и LGA1700.",
                    "Motherboards for AM4, AM5 and LGA1700 sockets."),
    "ram": ("Маҷмӯаҳои хотираи DDR4 ва DDR5 бо суръати баланд.",
            "Комплекты памяти DDR4 и DDR5 с высокой частотой.",
            "High-speed DDR4 and DDR5 memory kits."),
    "ssd": ("Накопителҳои зуд NVMe ва SATA барои системаву бозиҳо.",
            "Быстрые NVMe и SATA накопители для системы и игр.",
            "Fast NVMe and SATA drives for your OS and games."),
    "hdd": ("Дискҳои сахти ҳаҷмашон калон барои бойгонӣ ва медиа.",
            "Ёмкие жёсткие диски для архивов и медиатеки.",
            "High-capacity hard drives for archives and media."),
    "psu": ("Блокҳои барқи боэътимод бо сертификати 80 PLUS.",
            "Надёжные блоки питания с сертификатом 80 PLUS.",
            "Reliable 80 PLUS certified power supplies."),
    "case": ("Корпусҳо бо ҷараёни хуби ҳаво ва тарҳи муосир.",
             "Корпуса с хорошей продуваемостью и современным дизайном.",
             "Cases with great airflow and modern design."),
    "cooler": ("Кулерҳои ҳавоӣ ва системаҳои обии хунуккунӣ (AIO).",
               "Воздушные кулеры и системы жидкостного охлаждения (AIO).",
               "Air coolers and all-in-one liquid coolers."),
    "monitor": ("Мониторҳои бозӣ ва касбӣ аз Full HD то 4K.",
                "Игровые и профессиональные мониторы от Full HD до 4K.",
                "Gaming and professional monitors from Full HD to 4K."),
    "keyboard": ("Клавиатураҳои механикӣ ва офисӣ.", "Механические и офисные клавиатуры.",
                 "Mechanical and office keyboards."),
    "mouse": ("Мушҳои бозӣ ва офисӣ, симдор ва бесим.", "Игровые и офисные мыши, проводные и беспроводные.",
              "Gaming and office mice, wired and wireless."),
    "gaming_pc": ("Компютерҳои бозии тайёр, ки дар устохонаи мо ҷамъ ва санҷида шудаанд.",
                  "Готовые игровые компьютеры, собранные и протестированные в нашей мастерской.",
                  "Ready gaming PCs assembled and stress-tested in our workshop."),
    "office_pc": ("Компютерҳои ором ва камхарҷ барои офис ва хона.",
                  "Тихие и экономичные компьютеры для офиса и дома.",
                  "Quiet and efficient computers for office and home."),
    "laptop": ("Ноутбукҳо барои таҳсил, кор ва ҳаёти ҳаррӯза.", "Ноутбуки для учёбы, работы и жизни.",
               "Laptops for study, work and everyday life."),
    "gaming_laptop": ("Ноутбукҳои пурқуввати бозӣ бо графикаи GeForce RTX.",
                      "Мощные игровые ноутбуки с графикой GeForce RTX.",
                      "Powerful gaming laptops with GeForce RTX graphics."),
    "workstation": ("Истгоҳҳои корӣ барои 3D, видео ва ҳисобкуниҳо.",
                    "Рабочие станции для 3D, видео и вычислений.",
                    "Workstations for 3D, video and compute workloads."),
}

BRANDS = {
    "AMD": "USA", "Intel": "USA", "MSI": "Taiwan", "ASUS": "Taiwan", "Gigabyte": "Taiwan", "Sapphire": "Hong Kong",
    "PowerColor": "Taiwan", "XFX": "USA", "Kingston": "USA", "Corsair": "USA", "G.Skill": "Taiwan",
    "Samsung": "South Korea", "WD": "USA", "Crucial": "USA", "Seagate": "USA", "Deepcool": "China",
    "be quiet!": "Germany", "Seasonic": "Taiwan", "Cooler Master": "Taiwan", "NZXT": "USA", "Lian Li": "Taiwan",
    "Fractal Design": "Sweden", "Montech": "Taiwan", "Thermalright": "Taiwan", "Noctua": "Austria",
    "Arctic": "Switzerland", "LG": "South Korea", "Dell": "USA", "AOC": "Taiwan", "Logitech": "Switzerland",
    "Razer": "USA", "Keychron": "Hong Kong", "HyperX": "USA", "SteelSeries": "Denmark", "Apple": "USA",
    "Lenovo": "China", "HP": "USA", "Acer": "Taiwan", "TECHSTORE": "Tajikistan",
}

# Spec labels (tg, ru, en)
SPEC_LABELS = {
    "socket": ("Сокет", "Сокет", "Socket"),
    "cores": ("Ядроҳо / ҷараёнҳо", "Ядра / потоки", "Cores / threads"),
    "clock": ("Басомад", "Частота", "Clock speed"),
    "cache": ("Кэш L3", "Кэш L3", "L3 cache"),
    "tdp": ("Истеъмоли барқ (TDP)", "Тепловыделение (TDP)", "TDP"),
    "igpu": ("Графикаи дарунсохт", "Встроенная графика", "Integrated graphics"),
    "box_cooler": ("Кулер дар маҷмӯа", "Кулер в комплекте", "Cooler included"),
    "gpu_chip": ("Протсессори графикӣ", "Графический процессор", "GPU"),
    "vram": ("Хотираи видео", "Видеопамять", "Video memory"),
    "length": ("Дарозӣ", "Длина", "Length"),
    "outputs": ("Баромадҳо", "Видеовыходы", "Outputs"),
    "rec_psu": ("Блоки барқи тавсияшуда", "Рекомендуемый БП", "Recommended PSU"),
    "chipset": ("Чипсет", "Чипсет", "Chipset"),
    "form_factor": ("Форм-фактор", "Форм-фактор", "Form factor"),
    "memory_type": ("Навъи хотира", "Тип памяти", "Memory type"),
    "ram_slots": ("Ковокҳои хотира", "Слоты памяти", "Memory slots"),
    "m2_slots": ("Ковокҳои M.2", "Слоты M.2", "M.2 slots"),
    "max_ram": ("Ҳадди аксари хотира", "Макс. объём памяти", "Max memory"),
    "network": ("Шабака", "Сеть", "Networking"),
    "kit": ("Маҷмӯа", "Комплект", "Kit"),
    "speed": ("Суръат", "Частота", "Speed"),
    "timings": ("Таймингҳо", "Тайминги", "Timings"),
    "capacity": ("Ҳаҷм", "Объём", "Capacity"),
    "interface": ("Интерфейс", "Интерфейс", "Interface"),
    "read": ("Хондан", "Чтение", "Read speed"),
    "write": ("Навиштан", "Запись", "Write speed"),
    "tbw": ("Захираи навишт (TBW)", "Ресурс записи (TBW)", "Endurance (TBW)"),
    "rpm": ("Суръати гардиш", "Скорость вращения", "Spindle speed"),
    "wattage": ("Тавоноӣ", "Мощность", "Power"),
    "efficiency": ("Сертификат", "Сертификат", "Certificate"),
    "modular": ("Кабелҳои модулӣ", "Модульные кабели", "Modular cables"),
    "case_type": ("Навъи корпус", "Тип корпуса", "Case type"),
    "mb_support": ("Платаҳои дастгиришаванда", "Поддержка плат", "Motherboard support"),
    "max_gpu": ("Дарозии видеокарта то", "Длина видеокарты до", "Max GPU length"),
    "max_cooler": ("Баландии кулер то", "Высота кулера до", "Max cooler height"),
    "radiators": ("Радиаторҳо", "Радиаторы", "Radiators"),
    "cooler_type": ("Навъ", "Тип", "Type"),
    "sockets": ("Сокетҳо", "Сокеты", "Sockets"),
    "tdp_rating": ("Паҳнкунии гармӣ то", "Рассеивание до", "Cooling capacity"),
    "height": ("Баландӣ", "Высота", "Height"),
    "radiator": ("Радиатор", "Радиатор", "Radiator"),
    "diagonal": ("Диагонал", "Диагональ", "Diagonal"),
    "resolution": ("Ҳалнокӣ", "Разрешение", "Resolution"),
    "refresh": ("Басомади навсозӣ", "Частота обновления", "Refresh rate"),
    "panel": ("Матритса", "Матрица", "Panel"),
    "response": ("Вақти аксуламал", "Время отклика", "Response time"),
    "switches": ("Переключателҳо", "Переключатели", "Switches"),
    "connection": ("Пайвастшавӣ", "Подключение", "Connection"),
    "layout": ("Тарҳбандӣ", "Формат", "Layout"),
    "sensor": ("Сенсор", "Сенсор", "Sensor"),
    "dpi": ("DPI", "DPI", "DPI"),
    "weight": ("Вазн", "Вес", "Weight"),
    "cpu": ("Протсессор", "Процессор", "Processor"),
    "gpu": ("Видеокарта", "Видеокарта", "Graphics"),
    "ram": ("Хотираи оперативӣ", "Оперативная память", "Memory"),
    "storage": ("Накопител", "Накопитель", "Storage"),
    "screen": ("Экран", "Экран", "Display"),
    "battery": ("Батарея", "Аккумулятор", "Battery"),
    "os": ("Системаи амалиётӣ", "Операционная система", "Operating system"),
    "psu": ("Блоки барқ", "Блок питания", "Power supply"),
    "warranty": ("Кафолат", "Гарантия", "Warranty"),
}

YES = ("Ҳа", "Да", "Yes")
NO = ("Не", "Нет", "No")


def P(kind, brand, name, price, stock, compat=None, specs=None, power=0, old=None, featured=False, new=False,
      color="#7fd1a1", short=None):
    return {
        "kind": kind, "brand": brand, "name": name, "price": price, "stock": stock, "compat": compat or {},
        "specs": specs or [], "power": power, "old": old, "featured": featured, "new": new, "color": color,
        "short": short,
    }


def cpu(brand, name, price, stock, socket, cores, threads, base, boost, cache, tdp, igpu, box, power, **kw):
    return P("cpu", brand, name, price, stock,
             {"socket": socket, "tdp": tdp, "cores": cores, "threads": threads, "igpu": igpu, "box_cooler": box},
             [("socket", socket), ("cores", f"{cores} / {threads}"), ("clock", f"{base} – {boost} GHz"),
              ("cache", f"{cache} MB"), ("tdp", f"{tdp} W"), ("igpu", YES if igpu else NO),
              ("box_cooler", YES if box else NO)],
             power=power,
             short=(f"{cores} ядро / {threads} ҷараён, то {boost} GHz, сокети {socket}",
                    f"{cores} ядер / {threads} потоков, до {boost} ГГц, сокет {socket}",
                    f"{cores} cores / {threads} threads, up to {boost} GHz, {socket} socket"), **kw)


def gpu(brand, name, price, stock, chip, vendor, vram, length, tdp, rec, **kw):
    return P("gpu", brand, name, price, stock,
             {"chipset": vendor, "vram_gb": vram, "length_mm": length, "tdp": tdp, "recommended_psu": rec},
             [("gpu_chip", chip), ("vram", f"{vram} GB"), ("length", f"{length} mm"), ("tdp", f"{tdp} W"),
              ("rec_psu", f"{rec} W"), ("outputs", "HDMI 2.1, 3× DisplayPort")],
             power=tdp,
             short=(f"{chip}, {vram} GB хотираи видео, дарозиаш {length} мм",
                    f"{chip}, {vram} ГБ видеопамяти, длина {length} мм",
                    f"{chip}, {vram} GB VRAM, {length} mm long"), **kw)


def mb(brand, name, price, stock, socket, chipset, mem, ff, slots, m2, max_ram, net, **kw):
    return P("motherboard", brand, name, price, stock,
             {"socket": socket, "memory_type": mem, "form_factor": ff, "ram_slots": slots, "m2_slots": m2,
              "max_ram_gb": max_ram},
             [("socket", socket), ("chipset", chipset), ("form_factor", ff), ("memory_type", mem),
              ("ram_slots", str(slots)), ("m2_slots", str(m2)), ("max_ram", f"{max_ram} GB"), ("network", net)],
             power=45 if ff != "ITX" else 35,
             short=(f"Сокети {socket}, чипсети {chipset}, {mem}, {ff}",
                    f"Сокет {socket}, чипсет {chipset}, {mem}, {ff}",
                    f"{socket} socket, {chipset} chipset, {mem}, {ff}"), **kw)


def ram(brand, name, price, stock, mem, modules, per, speed, timings, **kw):
    total = modules * per
    return P("ram", brand, name, price, stock,
             {"memory_type": mem, "modules": modules, "capacity_gb": total, "speed": speed},
             [("memory_type", mem), ("kit", f"{modules} × {per} GB"), ("capacity", f"{total} GB"),
              ("speed", f"{speed} MT/s"), ("timings", timings)],
             power=3 * modules,
             short=(f"{mem}-{speed}, {modules}×{per} GB", f"{mem}-{speed}, {modules}×{per} ГБ",
                    f"{mem}-{speed}, {modules}×{per} GB"), **kw)


def ssd(brand, name, price, stock, iface, cap, read, write, tbw, **kw):
    label = "PCIe 4.0 NVMe M.2" if iface == "nvme" else "SATA III 2.5\""
    cap_txt = f"{cap // 1000} TB" if cap >= 1000 else f"{cap} GB"
    return P("ssd", brand, name, price, stock, {"interface": iface, "capacity_gb": cap},
             [("interface", label), ("capacity", cap_txt), ("read", f"{read} MB/s"), ("write", f"{write} MB/s"),
              ("tbw", f"{tbw} TB")],
             power=7 if iface == "nvme" else 4,
             short=(f"{cap_txt}, {label}, хондан то {read} MB/s", f"{cap_txt}, {label}, чтение до {read} МБ/с",
                    f"{cap_txt}, {label}, reads up to {read} MB/s"), **kw)


def hdd(brand, name, price, stock, cap_tb, rpm, cache, **kw):
    return P("hdd", brand, name, price, stock, {"capacity_gb": cap_tb * 1000, "rpm": rpm},
             [("capacity", f"{cap_tb} TB"), ("rpm", f"{rpm} rpm"), ("interface", "SATA III 3.5\""),
              ("cache", f"{cache} MB")],
             power=7,
             short=(f"{cap_tb} TB, {rpm} гардиш/дақ", f"{cap_tb} ТБ, {rpm} об/мин", f"{cap_tb} TB, {rpm} rpm"),
             **kw)


def psu(brand, name, price, stock, watt, eff, modular, **kw):
    return P("psu", brand, name, price, stock, {"wattage": watt, "efficiency": eff},
             [("wattage", f"{watt} W"), ("efficiency", f"80 PLUS {eff}"), ("modular", modular),
              ("form_factor", "ATX 3.0")],
             short=(f"{watt} W, 80 PLUS {eff}", f"{watt} Вт, 80 PLUS {eff}", f"{watt} W, 80 PLUS {eff}"), **kw)


STYLE_LABELS = {
    "mesh": ("Панели сетчатый", "Сетчатая передняя панель", "Mesh front panel"),
    "panoramic": ("Шишаи панорамӣ", "Панорамное стекло", "Panoramic glass"),
    "wood": ("Панели чӯбӣ", "Деревянная панель", "Wooden front panel"),
    "solid": ("Панели пӯшида, шумоҷаббанда", "Глухая панель с шумоизоляцией", "Solid sound-damped panel"),
}
FINISH_LABELS = {"black": ("Сиёҳ", "Чёрный", "Black"), "white": ("Сафед", "Белый", "White"), "gray": ("Хокистарӣ", "Серый", "Gray")}
SPEC_LABELS.update({"style": ("Тарҳ", "Дизайн", "Design"), "color": ("Ранг", "Цвет", "Color")})


def case(brand, name, price, stock, ctype, ffs, max_gpu, max_cool, rads, style="mesh", finish="black", dims=None, **kw):
    compat = {"case_type": ctype, "form_factors": ffs, "max_gpu_length": max_gpu, "max_cooler_height": max_cool,
              "radiators": rads, "style": style, "finish": finish}
    if dims:
        compat["dims"] = list(dims)
    item = _case(brand, name, price, stock, ctype, ffs, max_gpu, max_cool, rads, compat, **kw)
    item["specs"] += [("style", STYLE_LABELS[style]), ("color", FINISH_LABELS[finish])]
    if dims:
        item["specs"].append(("dimensions", f"{dims[0]} × {dims[1]} × {dims[2]} mm"))
    return item


SPEC_LABELS["dimensions"] = ("Андоза (Ш×Б×Ч)", "Размеры (Ш×В×Г)", "Dimensions (W×H×D)")


def _case(brand, name, price, stock, ctype, ffs, max_gpu, max_cool, rads, compat, **kw):
    return P("case", brand, name, price, stock, compat,
             [("case_type", ctype), ("mb_support", ", ".join(ffs)), ("max_gpu", f"{max_gpu} mm"),
              ("max_cooler", f"{max_cool} mm"), ("radiators", ", ".join(f"{r} mm" for r in rads))],
             short=(f"{ctype}, видеокарта то {max_gpu} мм, кулер то {max_cool} мм",
                    f"{ctype}, видеокарта до {max_gpu} мм, кулер до {max_cool} мм",
                    f"{ctype}, GPUs up to {max_gpu} mm, coolers up to {max_cool} mm"), **kw)


def cooler(brand, name, price, stock, ctype, sockets, rating, size, **kw):
    compat = {"type": ctype, "sockets": sockets, "tdp_rating": rating}
    if ctype == "air":
        compat["height_mm"] = size
        specs = [("cooler_type", ("Ҳавоӣ", "Воздушный", "Air")), ("height", f"{size} mm")]
        short = (f"Кулери ҳавоӣ, то {rating} W, баландиаш {size} мм", f"Воздушный кулер, до {rating} Вт, высота {size} мм",
                 f"Air cooler, up to {rating} W, {size} mm tall")
    else:
        compat["radiator_mm"] = size
        specs = [("cooler_type", ("Обӣ (AIO)", "Жидкостный (AIO)", "Liquid (AIO)")), ("radiator", f"{size} mm")]
        short = (f"Хунуккунии обӣ, радиатор {size} мм, то {rating} W",
                 f"Жидкостное охлаждение, радиатор {size} мм, до {rating} Вт",
                 f"Liquid cooler, {size} mm radiator, up to {rating} W")
    specs += [("sockets", ", ".join(sockets)), ("tdp_rating", f"{rating} W")]
    return P("cooler", brand, name, price, stock, compat, specs, power=5 if ctype == "air" else 15, short=short, **kw)


def monitor(brand, name, price, stock, diag, res, hz, panel, resp, **kw):
    return P("monitor", brand, name, price, stock,
             {"diagonal": diag, "refresh_rate": hz, "panel": panel, "resolution": res},
             [("diagonal", diag), ("resolution", res), ("refresh", f"{hz} Hz"), ("panel", panel),
              ("response", resp)],
             short=(f"{diag}, {res}, {hz} Hz, {panel}", f"{diag}, {res}, {hz} Гц, {panel}",
                    f"{diag}, {res}, {hz} Hz, {panel}"), **kw)


def keyboard(brand, name, price, stock, switch, conn, layout, **kw):
    return P("keyboard", brand, name, price, stock, {"switch_type": switch, "connection": conn, "layout": layout},
             [("switches", switch), ("connection", conn), ("layout", layout)],
             short=(f"{layout}, {switch}, {conn}", f"{layout}, {switch}, {conn}", f"{layout}, {switch}, {conn}"),
             **kw)


def mouse(brand, name, price, stock, sensor, dpi, weight, conn, **kw):
    return P("mouse", brand, name, price, stock, {"connection": conn},
             [("sensor", sensor), ("dpi", dpi), ("weight", f"{weight} g"), ("connection", conn)],
             short=(f"{sensor}, {dpi} DPI, {weight} г", f"{sensor}, {dpi} DPI, {weight} г",
                    f"{sensor}, {dpi} DPI, {weight} g"), **kw)


def system(kind, brand, name, price, stock, cpu_, gpu_, ram_gb, storage, extra=None, screen=None, **kw):
    compat = {"gpu_model": gpu_, "ram_gb": ram_gb}
    specs = [("cpu", cpu_), ("gpu", gpu_), ("ram", f"{ram_gb} GB"), ("storage", storage)]
    if screen:
        compat["screen"] = screen
        specs.insert(0, ("screen", screen))
    specs += extra or []
    specs.append(("os", ("Windows 11 Home", "Windows 11 Home", "Windows 11 Home")))
    return P(kind, brand, name, price, stock, compat, specs,
             short=(f"{cpu_}, {gpu_}, {ram_gb} GB, {storage}", f"{cpu_}, {gpu_}, {ram_gb} ГБ, {storage}",
                    f"{cpu_}, {gpu_}, {ram_gb} GB, {storage}"), **kw)


AM = ["AM4", "AM5", "LGA1700"]

PRODUCTS = [
    # ---------------------------------------------------------------- CPUs
    cpu("AMD", "AMD Ryzen 5 5600", 1450, 14, "AM4", 6, 12, 3.5, 4.4, 32, 65, False, True, 76, color="#e8613c"),
    cpu("AMD", "AMD Ryzen 5 7600", 2450, 11, "AM5", 6, 12, 3.8, 5.1, 32, 65, True, True, 88, color="#e8613c",
        featured=True),
    cpu("AMD", "AMD Ryzen 7 7800X3D", 4990, 6, "AM5", 8, 16, 4.2, 5.0, 96, 120, True, False, 120, color="#e8613c",
        featured=True, old=5390),
    cpu("AMD", "AMD Ryzen 9 7950X", 6890, 3, "AM5", 16, 32, 4.5, 5.7, 64, 170, True, False, 230, color="#e8613c"),
    cpu("Intel", "Intel Core i5-12400F", 1390, 17, "LGA1700", 6, 12, 2.5, 4.4, 18, 65, False, True, 90,
        color="#3d8bfd"),
    cpu("Intel", "Intel Core i5-14600K", 3650, 9, "LGA1700", 14, 20, 3.5, 5.3, 24, 181, True, False, 181,
        color="#3d8bfd", new=True),
    cpu("Intel", "Intel Core i7-14700K", 4690, 7, "LGA1700", 20, 28, 3.4, 5.6, 33, 253, True, False, 253,
        color="#3d8bfd", featured=True),
    cpu("Intel", "Intel Core i9-14900K", 6490, 2, "LGA1700", 24, 32, 3.2, 6.0, 36, 253, True, False, 253,
        color="#3d8bfd"),
    # ---------------------------------------------------------------- GPUs
    gpu("MSI", "MSI GeForce RTX 4060 Ventus 2X 8G OC", 3790, 12, "NVIDIA GeForce RTX 4060", "NVIDIA", 8, 199, 115,
        550, color="#76b900", featured=True),
    gpu("ASUS", "ASUS Dual GeForce RTX 4060 Ti 8GB", 4890, 8, "NVIDIA GeForce RTX 4060 Ti", "NVIDIA", 8, 227, 160,
        550, color="#76b900"),
    gpu("Gigabyte", "Gigabyte GeForce RTX 4070 SUPER Windforce OC 12G", 7490, 9, "NVIDIA GeForce RTX 4070 SUPER",
        "NVIDIA", 12, 261, 220, 650, color="#76b900", featured=True, new=True),
    gpu("ASUS", "ASUS TUF Gaming GeForce RTX 4070 Ti SUPER 16GB", 10490, 5, "NVIDIA GeForce RTX 4070 Ti SUPER",
        "NVIDIA", 16, 305, 285, 750, color="#76b900", old=11290),
    gpu("MSI", "MSI GeForce RTX 4080 SUPER 16G Gaming X Slim", 13990, 4, "NVIDIA GeForce RTX 4080 SUPER", "NVIDIA",
        16, 322, 320, 850, color="#76b900", new=True),
    gpu("ASUS", "ASUS ROG Strix GeForce RTX 4090 OC 24GB", 26900, 1, "NVIDIA GeForce RTX 4090", "NVIDIA", 24, 358,
        450, 1000, color="#76b900"),
    gpu("Sapphire", "Sapphire Pulse Radeon RX 7600 8GB", 3490, 10, "AMD Radeon RX 7600", "AMD", 8, 240, 165, 550,
        color="#ed1c24"),
    gpu("PowerColor", "PowerColor Hellhound Radeon RX 7800 XT 16GB", 6990, 6, "AMD Radeon RX 7800 XT", "AMD", 16,
        322, 263, 700, color="#ed1c24", old=7490),
    gpu("XFX", "XFX Speedster MERC 310 Radeon RX 7900 XTX 24GB", 12900, 0, "AMD Radeon RX 7900 XTX", "AMD", 24, 344,
        355, 850, color="#ed1c24"),
    # -------------------------------------------------------- motherboards
    mb("MSI", "MSI MAG B550 Tomahawk", 1690, 8, "AM4", "AMD B550", "DDR4", "ATX", 4, 2, 128, "2.5 GbE"),
    mb("ASUS", "ASUS Prime B650M-A WiFi II", 2090, 10, "AM5", "AMD B650", "DDR5", "mATX", 4, 2, 192,
       "2.5 GbE, Wi-Fi 6", featured=True),
    mb("Gigabyte", "Gigabyte B650 AORUS Elite AX", 2690, 7, "AM5", "AMD B650", "DDR5", "ATX", 4, 3, 192,
       "2.5 GbE, Wi-Fi 6E", new=True),
    mb("ASUS", "ASUS ROG Strix X670E-E Gaming WiFi", 5690, 3, "AM5", "AMD X670E", "DDR5", "ATX", 4, 4, 192,
       "2.5 GbE, Wi-Fi 6E"),
    mb("MSI", "MSI PRO B760M-A WiFi DDR4", 1790, 9, "LGA1700", "Intel B760", "DDR4", "mATX", 4, 2, 128,
       "2.5 GbE, Wi-Fi 6E"),
    mb("Gigabyte", "Gigabyte Z790 AORUS Elite AX", 3190, 6, "LGA1700", "Intel Z790", "DDR5", "ATX", 4, 4, 192,
       "2.5 GbE, Wi-Fi 6E", featured=True),
    mb("ASUS", "ASUS ROG Strix B760-I Gaming WiFi", 2690, 4, "LGA1700", "Intel B760", "DDR5", "ITX", 2, 2, 96,
       "2.5 GbE, Wi-Fi 6E"),
    # ------------------------------------------------------------------ RAM
    ram("Kingston", "Kingston FURY Beast 16GB (2×8GB) DDR4-3200", 590, 20, "DDR4", 2, 8, 3200, "CL16"),
    ram("Corsair", "Corsair Vengeance LPX 32GB (2×16GB) DDR4-3600", 1090, 12, "DDR4", 2, 16, 3600, "CL18"),
    ram("Kingston", "Kingston FURY Beast 32GB (2×16GB) DDR5-5600", 1290, 15, "DDR5", 2, 16, 5600, "CL36",
        featured=True),
    ram("G.Skill", "G.Skill Trident Z5 RGB 32GB (2×16GB) DDR5-6000", 1490, 10, "DDR5", 2, 16, 6000, "CL30",
        new=True, old=1690),
    ram("Corsair", "Corsair Dominator Titanium 64GB (2×32GB) DDR5-6600", 3190, 4, "DDR5", 2, 32, 6600, "CL32"),
    # ------------------------------------------------------------------ SSD
    ssd("Samsung", "Samsung 990 PRO 1TB", 1390, 14, "nvme", 1000, 7450, 6900, 600, featured=True),
    ssd("Samsung", "Samsung 990 PRO 2TB", 2390, 8, "nvme", 2000, 7450, 6900, 1200),
    ssd("WD", "WD_BLACK SN850X 1TB", 1190, 11, "nvme", 1000, 7300, 6300, 600, old=1350),
    ssd("Kingston", "Kingston NV2 1TB", 690, 25, "nvme", 1000, 3500, 2100, 320),
    ssd("Crucial", "Crucial MX500 1TB", 790, 9, "sata", 1000, 560, 510, 360),
    # ------------------------------------------------------------------ HDD
    hdd("Seagate", "Seagate BarraCuda 2TB", 690, 13, 2, 7200, 256),
    hdd("WD", "WD Blue 4TB", 1090, 7, 4, 5400, 256),
    hdd("Seagate", "Seagate IronWolf 8TB", 2490, 3, 8, 7200, 256),
    # ------------------------------------------------------------------ PSU
    psu("Deepcool", "Deepcool PK550D 550W", 590, 16, 550, "Bronze", NO),
    psu("Cooler Master", "Cooler Master MWE Gold 650 V2", 890, 12, 650, "Gold", NO),
    psu("Corsair", "Corsair RM750e 750W", 1290, 10, 750, "Gold", YES, featured=True),
    psu("be quiet!", "be quiet! Pure Power 12 M 850W", 1590, 7, 850, "Gold", YES, new=True),
    psu("Seasonic", "Seasonic Focus GX-1000 1000W", 2190, 5, 1000, "Gold", YES),
    psu("ASUS", "ASUS ROG Thor 1200W Platinum II", 4290, 2, 1200, "Platinum", YES),
    # ---------------------------------------------------------------- Cases
    case("NZXT", "NZXT H5 Flow", 1190, 9, "Mid Tower", ["ATX", "mATX", "ITX"], 365, 165, [240, 280], dims=(227, 464, 446),
         featured=True),
    case("Lian Li", "Lian Li O11 Dynamic EVO", 2090, 5, "Dual Chamber", ["E-ATX", "ATX", "mATX", "ITX"], 422, 167,
         [240, 280, 360], style="panoramic", dims=(285, 459, 465), new=True),
    case("Fractal Design", "Fractal Design North", 1690, 6, "Mid Tower", ["ATX", "mATX", "ITX"], 355, 170,
         [240, 280, 360], style="wood", dims=(215, 469, 447)),
    case("Deepcool", "Deepcool CH510", 890, 12, "Mid Tower", ["ATX", "mATX", "ITX"], 380, 175, [240, 280, 360],
         old=990),
    case("be quiet!", "be quiet! Pure Base 500DX", 1390, 7, "Mid Tower", ["ATX", "mATX", "ITX"], 369, 190,
         [240, 280, 360]),
    case("Cooler Master", "Cooler Master MasterBox NR200P", 1190, 4, "Mini-ITX", ["ITX"], 330, 155, [240, 280]),
    case("Montech", "Montech AIR 100 ARGB", 690, 10, "Mini Tower", ["mATX", "ITX"], 330, 161, [240]),
    # -------------------------------------------------------------- Coolers
    cooler("Deepcool", "Deepcool AK400", 390, 18, "air", AM, 220, 155),
    cooler("Thermalright", "Thermalright Peerless Assassin 120 SE", 450, 15, "air", AM, 245, 155, featured=True),
    cooler("Noctua", "Noctua NH-D15", 1390, 5, "air", AM, 250, 165),
    cooler("be quiet!", "be quiet! Dark Rock Pro 5", 1190, 4, "air", AM, 270, 168),
    cooler("Noctua", "Noctua NH-L9a-AM5", 590, 6, "air", ["AM4", "AM5"], 65, 37),
    cooler("Arctic", "Arctic Liquid Freezer III 360", 1290, 8, "aio", AM, 300, 360, new=True),
    cooler("NZXT", "NZXT Kraken 240", 1490, 5, "aio", AM, 250, 240),
    cooler("Corsair", "Corsair iCUE H150i Elite LCD XT", 3190, 2, "aio", AM, 320, 360),
    # ------------------------------------------------------------- Monitors
    monitor("ASUS", "ASUS TUF Gaming VG249Q3A", 1890, 9, "23.8\"", "1920×1080", 180, "IPS", "1 ms"),
    monitor("AOC", "AOC 24B2XH", 1090, 14, "23.8\"", "1920×1080", 75, "IPS", "4 ms"),
    monitor("Samsung", "Samsung Odyssey G5 27\" (LS27CG552)", 3290, 7, "27\"", "2560×1440", 165, "VA", "1 ms",
            old=3590),
    monitor("LG", "LG UltraGear 27GP850-B", 4190, 5, "27\"", "2560×1440", 180, "Nano IPS", "1 ms", featured=True),
    monitor("Dell", "Dell UltraSharp U2723QE", 6490, 3, "27\"", "3840×2160", 60, "IPS Black", "5 ms"),
    monitor("Samsung", "Samsung Odyssey OLED G8 34\"", 11900, 2, "34\"", "3440×1440", 175, "QD-OLED", "0.03 ms",
            new=True),
    # ------------------------------------------------------------ Keyboards
    keyboard("Logitech", "Logitech G PRO X TKL Lightspeed", 2190, 6, "GX Brown", "Lightspeed, Bluetooth, USB-C",
             "TKL", new=True),
    keyboard("Razer", "Razer BlackWidow V4", 1890, 5, "Razer Green", "USB", "Full size"),
    keyboard("Keychron", "Keychron K8 Pro", 1290, 8, "Gateron Brown", "Bluetooth, USB-C", "TKL"),
    keyboard("HyperX", "HyperX Alloy Origins Core", 990, 11, "HyperX Red", "USB-C", "TKL", old=1150),
    keyboard("Logitech", "Logitech MX Keys S", 1290, 9, "Scissor", "Bluetooth, Logi Bolt", "Full size"),
    # ---------------------------------------------------------------- Mice
    mouse("Logitech", "Logitech G PRO X Superlight 2", 1790, 7, "HERO 2", "32 000", 60, "Lightspeed",
          featured=True),
    mouse("Razer", "Razer DeathAdder V3", 790, 10, "Focus Pro 30K", "30 000", 59, "USB"),
    mouse("Logitech", "Logitech MX Master 3S", 1190, 8, "Darkfield", "8 000", 141, "Bluetooth, Logi Bolt"),
    mouse("SteelSeries", "SteelSeries Rival 3", 390, 16, "TrueMove Core", "8 500", 77, "USB"),
    # ---------------------------------------------------------- Gaming PCs
    system("gaming_pc", "TECHSTORE", "TECHSTORE Strike R5 · RTX 4060", 11900, 5, "AMD Ryzen 5 7600",
           "GeForce RTX 4060 8GB", 16, "1 TB NVMe", [("psu", "650 W Gold")], featured=True),
    system("gaming_pc", "TECHSTORE", "TECHSTORE Vortex i5 · RTX 4070 SUPER", 19900, 4, "Intel Core i5-14600K",
           "GeForce RTX 4070 SUPER 12GB", 32, "1 TB NVMe", [("psu", "750 W Gold")], new=True, old=21500),
    system("gaming_pc", "TECHSTORE", "TECHSTORE Titan R7 X3D · RTX 4080 SUPER", 31900, 2, "AMD Ryzen 7 7800X3D",
           "GeForce RTX 4080 SUPER 16GB", 32, "2 TB NVMe", [("psu", "850 W Gold")], featured=True),
    system("gaming_pc", "TECHSTORE", "TECHSTORE Apex i9 · RTX 4090", 49900, 1, "Intel Core i9-14900K",
           "GeForce RTX 4090 24GB", 64, "2 TB + 2 TB NVMe", [("psu", "1200 W Platinum")]),
    # ---------------------------------------------------------- Office PCs
    system("office_pc", "TECHSTORE", "TECHSTORE Office i3", 4290, 12, "Intel Core i3-14100", "Intel UHD 730", 8,
           "512 GB NVMe"),
    system("office_pc", "TECHSTORE", "TECHSTORE Office Pro i5", 6490, 8, "Intel Core i5-14400", "Intel UHD 730",
           16, "1 TB NVMe", featured=True),
    system("office_pc", "Lenovo", "Lenovo ThinkCentre neo 50s Gen 4", 5990, 6, "Intel Core i5-13400",
           "Intel UHD 730", 8, "512 GB NVMe"),
    # -------------------------------------------------------- Workstations
    system("workstation", "TECHSTORE", "TECHSTORE Creator R9 · RTX 4070 Ti SUPER", 34900, 2, "AMD Ryzen 9 7950X",
           "GeForce RTX 4070 Ti SUPER 16GB", 64, "2 TB NVMe + 4 TB HDD", [("psu", "1000 W Gold")], new=True),
    system("workstation", "Dell", "Dell Precision 3680 Tower", 29900, 2, "Intel Core i7-14700",
           "NVIDIA RTX A2000 12GB", 32, "1 TB NVMe"),
    # ------------------------------------------------------------- Laptops
    system("laptop", "Apple", "Apple MacBook Air 13\" M3 8/256", 12900, 6, "Apple M3 (8 CPU)", "Apple M3 (8 GPU)",
           8, "256 GB SSD", [("battery", "18 h")], screen="13.6\" Liquid Retina", featured=True),
    system("laptop", "Lenovo", "Lenovo IdeaPad Slim 3 15AMN8", 5490, 10, "AMD Ryzen 5 7520U", "AMD Radeon 610M",
           8, "512 GB SSD", screen="15.6\" FHD IPS"),
    system("laptop", "ASUS", "ASUS Vivobook 15 X1504VA", 6990, 7, "Intel Core i5-1335U", "Intel Iris Xe", 16,
           "512 GB SSD", screen="15.6\" FHD IPS", old=7490),
    system("laptop", "HP", "HP 250 G10", 4690, 9, "Intel Core i3-1315U", "Intel UHD", 8, "256 GB SSD",
           screen="15.6\" FHD"),
    system("laptop", "Lenovo", "Lenovo ThinkPad E14 Gen 5", 8990, 5, "Intel Core i5-1335U", "Intel Iris Xe", 16,
           "512 GB SSD", screen="14\" WUXGA IPS", new=True),
    # ------------------------------------------------------ Gaming laptops
    system("gaming_laptop", "ASUS", "ASUS TUF Gaming A15 FA507NV", 11900, 6, "AMD Ryzen 7 7735HS",
           "GeForce RTX 4060 8GB", 16, "512 GB SSD", screen="15.6\" FHD 144 Hz", featured=True),
    system("gaming_laptop", "Lenovo", "Lenovo Legion 5 16IRX9", 15900, 4, "Intel Core i7-14650HX",
           "GeForce RTX 4060 8GB", 16, "1 TB SSD", screen="16\" WQXGA 165 Hz", new=True),
    system("gaming_laptop", "MSI", "MSI Katana 15 B13VEK", 10490, 5, "Intel Core i7-13620H",
           "GeForce RTX 4050 6GB", 16, "512 GB SSD", screen="15.6\" FHD 144 Hz", old=11200),
    system("gaming_laptop", "ASUS", "ASUS ROG Strix G16 G614JIR", 21900, 2, "Intel Core i9-14900HX",
           "GeForce RTX 4070 8GB", 32, "1 TB SSD", screen="16\" QHD+ 240 Hz"),
    system("gaming_laptop", "Acer", "Acer Nitro V 15 ANV15-51", 8490, 0, "Intel Core i5-13420H",
           "GeForce RTX 3050 6GB", 16, "512 GB SSD", screen="15.6\" FHD 144 Hz"),
]

# Longer descriptions per kind; {name} is substituted.
DESCRIPTIONS = {
    "cpu": (
        "{name} — протсессор барои компютерҳои муосири бозӣ ва корӣ. Ядроҳои сершумор ва басомади баланд "
        "кори зуд дар бозиҳо, барномаҳои офисӣ ва таҳрири видеоро таъмин мекунанд. Ҳамаи протсессорҳо "
        "расман бо кафолат фурӯхта мешаванд.",
        "{name} — процессор для современных игровых и рабочих компьютеров. Многоядерная архитектура и "
        "высокие частоты обеспечивают быструю работу в играх, офисных программах и монтаже видео. "
        "Все процессоры продаются официально, с гарантией.",
        "{name} is a processor for modern gaming and work PCs. Its multi-core architecture and high clock "
        "speeds deliver fast performance in games, office software and video editing. Sold officially with "
        "warranty.",
    ),
    "gpu": (
        "{name} барои бозиҳои муосир бо трассировкаи нур ва технологияҳои масштабкунии зеҳнӣ. Системаи "
        "хунуккунии самаранок кори ором ва устуворро ҳатто зери сарбории дароз нигоҳ медорад.",
        "{name} для современных игр с трассировкой лучей и интеллектуальным масштабированием. Эффективная "
        "система охлаждения сохраняет тихую и стабильную работу даже под длительной нагрузкой.",
        "{name} handles modern games with ray tracing and AI upscaling. An efficient cooler keeps it quiet "
        "and stable even under long gaming sessions.",
    ),
    "motherboard": (
        "{name} — асоси боэътимод барои сохтани компютер: таъминоти барқи мустаҳкам, ковокҳои зуди M.2 ва "
        "пайвастҳои муосир. BIOS-и қулай танзимро осон мекунад.",
        "{name} — надёжная основа сборки: усиленная подсистема питания, быстрые слоты M.2 и современные "
        "интерфейсы. Удобный BIOS упрощает настройку.",
        "{name} is a solid foundation for your build: robust power delivery, fast M.2 slots and modern "
        "connectivity, plus an easy-to-use BIOS.",
    ),
    "ram": (
        "Маҷмӯаи хотираи {name} барои бозиҳо ва бисёрвазифагӣ. Профилҳои XMP/EXPO имкон медиҳанд, ки "
        "суръати номиналӣ бо як клик фаъол карда шавад.",
        "Комплект памяти {name} для игр и многозадачности. Профили XMP/EXPO позволяют включить "
        "заявленную частоту одним кликом.",
        "The {name} memory kit is built for gaming and multitasking. XMP/EXPO profiles enable the rated speed "
        "in one click.",
    ),
    "ssd": (
        "Накопители {name} боркунии системаву бозиҳоро чанд маротиба тезтар мекунад. Захираи баланди "
        "навишт ва кафолати дарозмуддат.",
        "Накопитель {name} в разы ускоряет загрузку системы и игр. Высокий ресурс записи и долгая гарантия.",
        "The {name} drive makes your OS and games load many times faster, with high endurance and a long "
        "warranty.",
    ),
    "hdd": (
        "Диски сахти {name} барои нигоҳдории аксҳо, видео ва нусхаҳои эҳтиётӣ.",
        "Жёсткий диск {name} для хранения фото, видео и резервных копий.",
        "The {name} hard drive stores photos, videos and backups.",
    ),
    "psu": (
        "Блоки барқи {name} бо самаранокии баланд ва ҳимояи пурра (OVP, UVP, OCP, SCP). Барқи устувор — "
        "асоси кори дарозмуддати компютер.",
        "Блок питания {name} с высоким КПД и полным набором защит (OVP, UVP, OCP, SCP). Стабильное питание — "
        "залог долгой работы компьютера.",
        "The {name} power supply offers high efficiency and full protection (OVP, UVP, OCP, SCP) — stable "
        "power for a long-lasting PC.",
    ),
    "case": (
        "Корпуси {name} бо ҷараёни хуби ҳаво, идоракунии қулайи кабелҳо ва ҷой барои ҷузъҳои калон.",
        "Корпус {name} с отличной продуваемостью, удобной прокладкой кабелей и местом для крупных "
        "комплектующих.",
        "The {name} case offers excellent airflow, easy cable management and room for large components.",
    ),
    "cooler": (
        "Системаи хунуккунии {name} ҳарорати протсессорро паст ва садоро ором нигоҳ медорад.",
        "Система охлаждения {name} держит температуру процессора низкой, а шум — минимальным.",
        "The {name} keeps CPU temperatures low and noise to a minimum.",
    ),
    "monitor": (
        "Монитори {name} бо тасвири равшан ва рангҳои дақиқ барои бозӣ ва кор.",
        "Монитор {name} с чёткой картинкой и точной цветопередачей для игр и работы.",
        "The {name} monitor delivers a crisp image and accurate colour for gaming and work.",
    ),
    "keyboard": (
        "Клавиатураи {name} — чопи бароҳат ва сохти мустаҳкам барои истифодаи ҳаррӯза.",
        "Клавиатура {name} — комфортный набор и прочная конструкция для ежедневного использования.",
        "The {name} keyboard offers comfortable typing and a sturdy build for daily use.",
    ),
    "mouse": (
        "Муши {name} бо сенсори дақиқ ва шакли эргономикӣ.",
        "Мышь {name} с точным сенсором и эргономичной формой.",
        "The {name} mouse features a precise sensor and an ergonomic shape.",
    ),
    "gaming_pc": (
        "{name} дар устохонаи TECHSTORE ҷамъ, бо тестҳои стрессӣ санҷида ва бо Windows 11 насб шудааст. "
        "Кафолат барои тамоми система — 24 моҳ.",
        "{name} собран в мастерской TECHSTORE, прошёл стресс-тесты и поставляется с установленной Windows 11. "
        "Гарантия на всю систему — 24 месяца.",
        "{name} is assembled in the TECHSTORE workshop, stress-tested and shipped with Windows 11 installed. "
        "24-month warranty on the whole system.",
    ),
    "office_pc": (
        "{name} — компютери ором ва камхарҷ барои ҳуҷҷатҳо, интернет ва ҳисобдорӣ.",
        "{name} — тихий и экономичный компьютер для документов, интернета и бухгалтерии.",
        "{name} is a quiet, efficient computer for documents, browsing and accounting.",
    ),
    "laptop": (
        "Ноутбуки {name} — сабук ва мустақил барои таҳсил ва кор дар ҳама ҷо.",
        "Ноутбук {name} — лёгкий и автономный для учёбы и работы где угодно.",
        "The {name} laptop is light and long-lasting for study and work anywhere.",
    ),
    "gaming_laptop": (
        "Ноутбуки бозии {name} бо графикаи GeForce RTX ва экрани басомадаш баланд.",
        "Игровой ноутбук {name} с графикой GeForce RTX и высокочастотным экраном.",
        "The {name} gaming laptop with GeForce RTX graphics and a high refresh-rate display.",
    ),
    "workstation": (
        "Истгоҳи кории {name} барои 3D, монтажи видео ва ҳисобкуниҳои вазнин.",
        "Рабочая станция {name} для 3D, монтажа видео и тяжёлых вычислений.",
        "The {name} workstation for 3D, video editing and heavy compute.",
    ),
}


# ---------------------------------------------------------------------------
# Extended catalogue
# ---------------------------------------------------------------------------
BRANDS.update({"ASRock": "Taiwan", "TeamGroup": "Taiwan", "ID-COOLING": "China", "Xiaomi": "China",
               "Philips": "Netherlands", "Glorious": "USA", "A4Tech": "Taiwan", "Huawei": "China"})


def laptop(brand, name, price, stock, cpu_, gpu_, ram_gb, storage, screen, kind="laptop", **kw):
    return system(kind, brand, name, price, stock, cpu_, gpu_, ram_gb, storage, screen=screen, **kw)


PRODUCTS += [
    # CPUs
    cpu("AMD", "AMD Ryzen 5 8600G", 2290, 12, "AM5", 6, 12, 4.3, 5.0, 16, 65, True, True, 88, color="#e8613c"),
    cpu("AMD", "AMD Ryzen 7 7700", 3390, 8, "AM5", 8, 16, 3.8, 5.3, 32, 65, True, True, 95, color="#e8613c"),
    cpu("AMD", "AMD Ryzen 7 9700X", 3990, 9, "AM5", 8, 16, 3.8, 5.5, 32, 65, True, False, 100, color="#e8613c", new=True),
    cpu("AMD", "AMD Ryzen 9 9950X", 7990, 3, "AM5", 16, 32, 4.3, 5.7, 64, 170, True, False, 230, color="#e8613c", new=True),
    cpu("AMD", "AMD Ryzen 7 5800X3D", 3290, 4, "AM4", 8, 16, 3.4, 4.5, 96, 105, False, False, 110, color="#e8613c", old=3590),
    cpu("Intel", "Intel Core i3-14100F", 1090, 18, "LGA1700", 4, 8, 3.5, 4.7, 12, 58, False, True, 70, color="#3d8bfd"),
    cpu("Intel", "Intel Core i5-14400F", 2150, 14, "LGA1700", 10, 16, 2.5, 4.7, 20, 65, False, True, 110, color="#3d8bfd", featured=True),
    cpu("Intel", "Intel Core i7-14700F", 4250, 6, "LGA1700", 20, 28, 2.1, 5.4, 33, 219, False, True, 219, color="#3d8bfd"),
    # GPUs
    gpu("Gigabyte", "Gigabyte GeForce RTX 3050 WINDFORCE OC 6G", 2190, 14, "NVIDIA GeForce RTX 3050", "NVIDIA", 6, 192, 70, 350, color="#76b900"),
    gpu("Gigabyte", "Gigabyte GeForce RTX 4060 Eagle OC 8G", 3890, 10, "NVIDIA GeForce RTX 4060", "NVIDIA", 8, 272, 115, 550, color="#76b900"),
    gpu("MSI", "MSI GeForce RTX 4060 Ti Gaming X 16G", 5890, 6, "NVIDIA GeForce RTX 4060 Ti", "NVIDIA", 16, 247, 165, 550, color="#76b900"),
    gpu("ASUS", "ASUS Dual GeForce RTX 4070 12GB", 6890, 7, "NVIDIA GeForce RTX 4070", "NVIDIA", 12, 267, 200, 650, color="#76b900", old=7290),
    gpu("MSI", "MSI GeForce RTX 4070 Ti SUPER Ventus 3X 16G", 9990, 5, "NVIDIA GeForce RTX 4070 Ti SUPER", "NVIDIA", 16, 308, 285, 750, color="#76b900"),
    gpu("Gigabyte", "Gigabyte GeForce RTX 4080 SUPER Gaming OC 16G", 14490, 3, "NVIDIA GeForce RTX 4080 SUPER", "NVIDIA", 16, 342, 320, 850, color="#76b900"),
    gpu("Sapphire", "Sapphire Nitro+ Radeon RX 7700 XT 12GB", 5690, 6, "AMD Radeon RX 7700 XT", "AMD", 12, 310, 245, 700, color="#ed1c24", new=True),
    gpu("XFX", "XFX Speedster QICK 319 Radeon RX 7800 XT 16GB", 7190, 5, "AMD Radeon RX 7800 XT", "AMD", 16, 335, 263, 750, color="#ed1c24"),
    gpu("PowerColor", "PowerColor Red Devil Radeon RX 7900 XT 20GB", 10900, 2, "AMD Radeon RX 7900 XT", "AMD", 20, 338, 315, 800, color="#ed1c24"),
    # Motherboards
    mb("ASRock", "ASRock B550M Pro4", 1290, 9, "AM4", "AMD B550", "DDR4", "mATX", 4, 2, 128, "1 GbE"),
    mb("ASRock", "ASRock B650M Pro RS WiFi", 1890, 11, "AM5", "AMD B650", "DDR5", "mATX", 4, 3, 192, "2.5 GbE, Wi-Fi 6E"),
    mb("ASUS", "ASUS TUF Gaming B650-PLUS WiFi", 2490, 7, "AM5", "AMD B650", "DDR5", "ATX", 4, 3, 192, "2.5 GbE, Wi-Fi 6"),
    mb("MSI", "MSI MAG X670E Tomahawk WiFi", 3890, 4, "AM5", "AMD X670E", "DDR5", "ATX", 4, 4, 256, "2.5 GbE, Wi-Fi 6E", new=True),
    mb("ASUS", "ASUS ROG Strix B650E-I Gaming WiFi", 3190, 3, "AM5", "AMD B650E", "DDR5", "ITX", 2, 2, 96, "2.5 GbE, Wi-Fi 6E"),
    mb("Gigabyte", "Gigabyte B760M DS3H DDR4", 1350, 12, "LGA1700", "Intel B760", "DDR4", "mATX", 4, 2, 128, "2.5 GbE"),
    mb("MSI", "MSI MAG Z790 Tomahawk WiFi", 3490, 5, "LGA1700", "Intel Z790", "DDR5", "ATX", 4, 4, 192, "2.5 GbE, Wi-Fi 6E"),
    # RAM
    ram("Kingston", "Kingston FURY Beast 8GB (1×8GB) DDR4-3200", 290, 25, "DDR4", 1, 8, 3200, "CL16"),
    ram("Crucial", "Crucial Pro 32GB (2×16GB) DDR4-3200", 890, 10, "DDR4", 2, 16, 3200, "CL22"),
    ram("G.Skill", "G.Skill Ripjaws S5 32GB (2×16GB) DDR5-6000", 1350, 12, "DDR5", 2, 16, 6000, "CL30"),
    ram("Corsair", "Corsair Vengeance RGB 32GB (2×16GB) DDR5-6000", 1550, 9, "DDR5", 2, 16, 6000, "CL36", featured=True),
    ram("TeamGroup", "TeamGroup T-Force Delta RGB 32GB (2×16GB) DDR5-6400", 1450, 7, "DDR5", 2, 16, 6400, "CL40"),
    ram("Kingston", "Kingston FURY Beast RGB 64GB (2×32GB) DDR5-6000", 2690, 5, "DDR5", 2, 32, 6000, "CL30"),
    # SSD
    ssd("Samsung", "Samsung 990 EVO Plus 1TB", 990, 15, "nvme", 1000, 7150, 6300, 600, new=True),
    ssd("Samsung", "Samsung 870 EVO 500GB", 590, 13, "sata", 500, 560, 530, 300),
    ssd("WD", "WD_BLACK SN850X 2TB", 2090, 6, "nvme", 2000, 7300, 6600, 1200),
    ssd("Crucial", "Crucial T500 1TB", 1090, 9, "nvme", 1000, 7300, 6800, 600),
    ssd("Kingston", "Kingston KC3000 2TB", 1890, 5, "nvme", 2000, 7000, 7000, 1600),
    ssd("Crucial", "Crucial P3 Plus 2TB", 1390, 10, "nvme", 2000, 5000, 4200, 440, old=1550),
    # HDD
    hdd("Seagate", "Seagate BarraCuda 1TB", 490, 16, 1, 7200, 64),
    hdd("WD", "WD Red Plus 4TB", 1450, 6, 4, 5400, 256),
    # PSU
    psu("MSI", "MSI MAG A650BN 650W", 650, 14, 650, "Bronze", NO),
    psu("Corsair", "Corsair RM850x 850W", 1790, 7, 850, "Gold", YES, featured=True),
    psu("Cooler Master", "Cooler Master V850 SFX Gold", 1990, 4, 850, "Gold", YES),
    psu("be quiet!", "be quiet! Straight Power 12 1000W", 2690, 3, 1000, "Platinum", YES),
    # Cases
    case("Corsair", "Corsair 4000D Airflow", 1290, 8, "Mid Tower", ["ATX", "mATX", "ITX"], 360, 170, [240, 280, 360], featured=True),
    case("NZXT", "NZXT H9 Flow", 2390, 4, "Dual Chamber", ["ATX", "mATX", "ITX"], 435, 165, [240, 280, 360], style="panoramic", dims=(290, 495, 466), new=True),
    case("Fractal Design", "Fractal Design Pop Air", 990, 9, "Mid Tower", ["ATX", "mATX", "ITX"], 405, 170, [240, 280]),
    case("Lian Li", "Lian Li Lancool 216", 1190, 7, "Mid Tower", ["E-ATX", "ATX", "mATX", "ITX"], 392, 180, [240, 280, 360]),
    case("Cooler Master", "Cooler Master MasterBox Q300L", 590, 12, "Mini Tower", ["mATX", "ITX"], 360, 157, [240]),
    # Coolers
    cooler("ID-COOLING", "ID-COOLING SE-224-XTS", 290, 20, "air", AM, 220, 154),
    cooler("be quiet!", "be quiet! Pure Rock 2", 450, 11, "air", AM, 150, 155),
    cooler("Deepcool", "Deepcool AK620", 790, 8, "air", AM, 260, 160, featured=True),
    cooler("Arctic", "Arctic Liquid Freezer III 240", 990, 9, "aio", AM, 260, 240),
    cooler("Deepcool", "Deepcool LE720", 1090, 6, "aio", AM, 300, 360, old=1250),
    # Monitors
    monitor("LG", "LG 24MR400-B", 1050, 15, "23.8\"", "1920×1080", 100, "IPS", "5 ms"),
    monitor("Philips", "Philips 27E1N1300AE", 1390, 10, "27\"", "1920×1080", 100, "IPS", "1 ms"),
    monitor("Xiaomi", "Xiaomi Gaming Monitor G27Qi", 2590, 9, "27\"", "2560×1440", 180, "Fast IPS", "1 ms", new=True),
    monitor("AOC", "AOC CQ32G3SE", 2690, 6, "31.5\"", "2560×1440", 165, "VA", "1 ms"),
    monitor("MSI", "MSI MAG 274QRF QD E2", 3490, 7, "27\"", "2560×1440", 180, "Rapid IPS", "1 ms", featured=True),
    monitor("Dell", "Dell S2721DGF", 3690, 4, "27\"", "2560×1440", 165, "Fast IPS", "1 ms"),
    monitor("Samsung", "Samsung Odyssey G7 32\" (LS32BG702)", 7490, 3, "32\"", "3840×2160", 144, "IPS", "1 ms"),
    monitor("ASUS", "ASUS ROG Swift OLED PG27AQDM", 9990, 2, "26.5\"", "2560×1440", 240, "OLED", "0.03 ms", new=True),
    # Keyboards
    keyboard("Logitech", "Logitech G213 Prodigy", 550, 14, "Membrane", "USB", "Full size"),
    keyboard("A4Tech", "A4Tech Bloody B820R", 590, 12, "LK Blue", "USB", "Full size"),
    keyboard("Keychron", "Keychron K2 V2", 990, 9, "Gateron Red", "Bluetooth, USB-C", "75%"),
    keyboard("Razer", "Razer Huntsman Mini", 1290, 6, "Razer Optical", "USB-C", "60%"),
    keyboard("SteelSeries", "SteelSeries Apex 7 TKL", 1690, 5, "SteelSeries Red", "USB", "TKL"),
    # Mice
    mouse("Logitech", "Logitech G102 Lightsync", 220, 30, "Mercury", "8 000", 85, "USB"),
    mouse("Glorious", "Glorious Model O 2", 690, 9, "BAMF 2.0", "26 000", 59, "USB"),
    mouse("SteelSeries", "SteelSeries Aerox 3 Wireless", 850, 8, "TrueMove Air", "18 000", 68, "2.4 GHz, Bluetooth"),
    mouse("Logitech", "Logitech G502 X Plus", 1690, 6, "HERO 25K", "25 600", 106, "Lightspeed"),
    mouse("Razer", "Razer Viper V3 Pro", 1890, 4, "Focus Pro 35K", "35 000", 54, "HyperSpeed", new=True),
    # Gaming PCs
    system("gaming_pc", "TECHSTORE", "TECHSTORE Start i3 · RTX 3050", 7490, 6, "Intel Core i3-14100F", "GeForce RTX 3050 6GB", 16,
           "512 GB NVMe", [("psu", "550 W Bronze")]),
    system("gaming_pc", "TECHSTORE", "TECHSTORE Pulse R5 · RX 7700 XT", 14900, 4, "AMD Ryzen 5 7600", "Radeon RX 7700 XT 12GB", 32,
           "1 TB NVMe", [("psu", "750 W Gold")], new=True),
    system("gaming_pc", "TECHSTORE", "TECHSTORE Nova i7 · RTX 4070 Ti SUPER", 26900, 3, "Intel Core i7-14700F",
           "GeForce RTX 4070 Ti SUPER 16GB", 32, "2 TB NVMe", [("psu", "850 W Gold")], featured=True),
    system("gaming_pc", "TECHSTORE", "TECHSTORE Stream R7 · RX 7900 XT", 27900, 2, "AMD Ryzen 7 9700X", "Radeon RX 7900 XT 20GB", 32,
           "2 TB NVMe", [("psu", "850 W Gold")]),
    # Office PCs
    system("office_pc", "TECHSTORE", "TECHSTORE Office R5", 5690, 9, "AMD Ryzen 5 8600G", "AMD Radeon 760M", 16, "1 TB NVMe"),
    system("office_pc", "HP", "HP Pro SFF 400 G9", 7290, 5, "Intel Core i5-13500", "Intel UHD 770", 16, "512 GB NVMe"),
    system("office_pc", "Dell", "Dell OptiPlex 7010 Tower", 9490, 4, "Intel Core i7-13700", "Intel UHD 770", 16, "512 GB NVMe"),
    # Workstations
    system("workstation", "Lenovo", "Lenovo ThinkStation P3 Tower", 45900, 1, "Intel Core i9-14900K", "NVIDIA RTX A4000 16GB", 64,
           "2 TB NVMe"),
    system("workstation", "TECHSTORE", "TECHSTORE Render i9 · RTX 4090", 59900, 1, "Intel Core i9-14900K", "GeForce RTX 4090 24GB",
           128, "4 TB NVMe", [("psu", "1200 W Platinum")]),
    # Laptops
    laptop("Apple", "Apple MacBook Air 13\" M2 8/256", 10490, 7, "Apple M2 (8 CPU)", "Apple M2 (8 GPU)", 8, "256 GB SSD",
           "13.6\" Liquid Retina", old=11490),
    laptop("Apple", "Apple MacBook Air 15\" M3 16/512", 19900, 4, "Apple M3 (8 CPU)", "Apple M3 (10 GPU)", 16, "512 GB SSD",
           "15.3\" Liquid Retina", new=True),
    laptop("Apple", "Apple MacBook Pro 14\" M4 16/512", 23900, 3, "Apple M4 (10 CPU)", "Apple M4 (10 GPU)", 16, "512 GB SSD",
           "14.2\" Liquid Retina XDR", new=True, featured=True),
    laptop("Lenovo", "Lenovo ThinkBook 15 G4 IAP", 6490, 9, "Intel Core i5-1235U", "Intel Iris Xe", 8, "512 GB SSD", "15.6\" FHD IPS"),
    laptop("Lenovo", "Lenovo IdeaPad Slim 5 14AHP9", 9490, 6, "AMD Ryzen 7 8845HS", "AMD Radeon 780M", 16, "1 TB SSD",
           "14\" WUXGA OLED", featured=True),
    laptop("Lenovo", "Lenovo Yoga Slim 7 14IMH9", 13900, 4, "Intel Core Ultra 7 155H", "Intel Arc", 16, "1 TB SSD", "14\" 2.8K OLED"),
    laptop("Lenovo", "Lenovo ThinkPad T14 Gen 5", 14900, 3, "Intel Core Ultra 5 135U", "Intel Graphics", 16, "512 GB SSD",
           "14\" WUXGA IPS"),
    laptop("ASUS", "ASUS Vivobook 16 X1605VA", 7690, 8, "Intel Core i5-1335U", "Intel Iris Xe", 16, "512 GB SSD", "16\" WUXGA IPS"),
    laptop("ASUS", "ASUS ExpertBook B1 B1502CBA", 6190, 7, "Intel Core i5-1235U", "Intel Iris Xe", 8, "512 GB SSD", "15.6\" FHD"),
    laptop("ASUS", "ASUS Zenbook 14 OLED UX3405MA", 13490, 4, "Intel Core Ultra 7 155H", "Intel Arc", 16, "1 TB SSD",
           "14\" 3K OLED 120 Hz", new=True),
    laptop("HP", "HP 15-fd0", 6290, 10, "Intel Core i5-1335U", "Intel Iris Xe", 8, "512 GB SSD", "15.6\" FHD IPS"),
    laptop("HP", "HP Pavilion 15-eg3", 8690, 6, "Intel Core i7-1355U", "Intel Iris Xe", 16, "512 GB SSD", "15.6\" FHD IPS"),
    laptop("HP", "HP EliteBook 840 G10", 15900, 3, "Intel Core i7-1355U", "Intel Iris Xe", 16, "512 GB SSD", "14\" WUXGA IPS"),
    laptop("Dell", "Dell Inspiron 15 3530", 6690, 8, "Intel Core i5-1335U", "Intel Iris Xe", 8, "512 GB SSD", "15.6\" FHD 120 Hz"),
    laptop("Dell", "Dell Latitude 5440", 11900, 4, "Intel Core i5-1345U", "Intel Iris Xe", 16, "512 GB SSD", "14\" FHD IPS"),
    laptop("Dell", "Dell XPS 13 9340", 18900, 2, "Intel Core Ultra 7 155H", "Intel Arc", 16, "512 GB SSD", "13.4\" FHD+ IPS"),
    laptop("Acer", "Acer Aspire 5 A515-58M", 6990, 7, "Intel Core i5-1335U", "Intel Iris Xe", 16, "512 GB SSD", "15.6\" FHD IPS"),
    laptop("Acer", "Acer Swift Go 14 SFG14-72", 9890, 5, "Intel Core Ultra 5 125H", "Intel Arc", 16, "512 GB SSD",
           "14\" 2.8K OLED", old=10690),
    laptop("Huawei", "Huawei MateBook D 16", 7990, 6, "Intel Core i5-12450H", "Intel UHD", 16, "512 GB SSD", "16\" WUXGA IPS"),
    laptop("Xiaomi", "Xiaomi Redmi Book 15", 4290, 11, "Intel Core i3-1115G4", "Intel UHD", 8, "256 GB SSD", "15.6\" FHD"),
    # Gaming laptops
    laptop("ASUS", "ASUS TUF Gaming F15 FX507ZC", 8990, 7, "Intel Core i5-12500H", "GeForce RTX 3050 4GB", 16, "512 GB SSD",
           "15.6\" FHD 144 Hz", kind="gaming_laptop", old=9690),
    laptop("MSI", "MSI Thin GF63 12VE", 8290, 6, "Intel Core i5-12450H", "GeForce RTX 4050 6GB", 8, "512 GB SSD",
           "15.6\" FHD 144 Hz", kind="gaming_laptop"),
    laptop("Lenovo", "Lenovo LOQ 15IRX9", 9990, 8, "Intel Core i5-13450HX", "GeForce RTX 4050 6GB", 16, "512 GB SSD",
           "15.6\" FHD 144 Hz", kind="gaming_laptop", featured=True),
    laptop("HP", "HP Victus 16-r0", 10900, 5, "Intel Core i5-13500H", "GeForce RTX 4050 6GB", 16, "512 GB SSD",
           "16.1\" FHD 144 Hz", kind="gaming_laptop"),
    laptop("Dell", "Dell G15 5530", 13900, 4, "Intel Core i7-13650HX", "GeForce RTX 4060 8GB", 16, "1 TB SSD",
           "15.6\" FHD 165 Hz", kind="gaming_laptop"),
    laptop("Acer", "Acer Predator Helios Neo 16", 15490, 4, "Intel Core i7-14700HX", "GeForce RTX 4060 8GB", 16, "1 TB SSD",
           "16\" WQXGA 165 Hz", kind="gaming_laptop", new=True),
    laptop("HP", "HP Omen 16-wf0", 17900, 3, "Intel Core i7-13700HX", "GeForce RTX 4070 8GB", 16, "1 TB SSD",
           "16.1\" QHD 165 Hz", kind="gaming_laptop"),
    laptop("ASUS", "ASUS ROG Zephyrus G14 GA403UV", 22900, 2, "AMD Ryzen 9 8945HS", "GeForce RTX 4060 8GB", 16, "1 TB SSD",
           "14\" 3K OLED 120 Hz", kind="gaming_laptop", new=True),
    laptop("MSI", "MSI Raider GE78 HX 14VHG", 39900, 1, "Intel Core i9-14900HX", "GeForce RTX 4080 12GB", 32, "2 TB SSD",
           "17\" QHD+ 240 Hz", kind="gaming_laptop"),
    laptop("Lenovo", "Lenovo Legion Pro 7 16IRX9H", 44900, 1, "Intel Core i9-14900HX", "GeForce RTX 4090 16GB", 32, "2 TB SSD",
           "16\" WQXGA 240 Hz", kind="gaming_laptop", featured=True),
]


# More cases: white, panoramic, wooden, sound-damped, full tower
PRODUCTS += [
    case("NZXT", "NZXT H5 Flow White", 1250, 7, "Mid Tower", ["ATX", "mATX", "ITX"], 365, 165, [240, 280], finish="white",
         dims=(227, 464, 446)),
    case("Corsair", "Corsair 5000D Airflow White", 1890, 5, "Mid Tower", ["E-ATX", "ATX", "mATX", "ITX"], 420, 170, [240, 280, 360],
         finish="white", dims=(245, 520, 520)),
    case("Lian Li", "Lian Li O11 Vision", 1990, 4, "Dual Chamber", ["E-ATX", "ATX", "mATX", "ITX"], 455, 167, [240, 280, 360],
         style="panoramic", dims=(304, 464, 465), new=True),
    case("Lian Li", "Lian Li O11 Dynamic EVO White", 2190, 4, "Dual Chamber", ["E-ATX", "ATX", "mATX", "ITX"], 422, 167,
         [240, 280, 360], style="panoramic", finish="white", dims=(285, 459, 465)),
    case("Hyte", "Hyte Y60", 2290, 3, "Dual Chamber", ["ATX", "mATX", "ITX"], 375, 160, [240, 280, 360], style="panoramic",
         dims=(285, 462, 456)),
    case("Hyte", "Hyte Y70 Snow White", 2990, 2, "Dual Chamber", ["E-ATX", "ATX", "mATX", "ITX"], 422, 180, [240, 280, 360],
         style="panoramic", finish="white", dims=(320, 470, 470), new=True),
    case("Montech", "Montech King 95 Pro", 1690, 6, "Dual Chamber", ["E-ATX", "ATX", "mATX", "ITX"], 420, 175, [240, 280, 360],
         style="panoramic", dims=(300, 470, 500), featured=True),
    case("Corsair", "Corsair 2500X", 1690, 4, "Dual Chamber", ["mATX", "ITX"], 400, 180, [240, 280, 360], style="panoramic",
         dims=(304, 376, 469)),
    case("Phanteks", "Phanteks NV7", 3290, 2, "Full Tower", ["E-ATX", "ATX", "mATX", "ITX"], 450, 175, [240, 280, 360],
         style="panoramic", dims=(300, 570, 600)),
    case("Fractal Design", "Fractal Design Define 7", 2190, 3, "Mid Tower", ["E-ATX", "ATX", "mATX", "ITX"], 491, 185,
         [240, 280, 360], style="solid", dims=(240, 475, 547)),
    case("Fractal Design", "Fractal Design Torrent", 2690, 3, "Mid Tower", ["E-ATX", "ATX", "mATX", "ITX"], 461, 188,
         [240, 280, 360], dims=(242, 530, 544)),
    case("Fractal Design", "Fractal Design North Chalk White", 1790, 4, "Mid Tower", ["ATX", "mATX", "ITX"], 355, 170,
         [240, 280, 360], style="wood", finish="white", dims=(215, 469, 447)),
    case("be quiet!", "be quiet! Shadow Base 800 DX", 2490, 3, "Full Tower", ["E-ATX", "ATX", "mATX", "ITX"], 450, 180,
         [240, 280, 360], dims=(240, 540, 500)),
    case("Deepcool", "Deepcool CH560", 1050, 9, "Mid Tower", ["E-ATX", "ATX", "mATX", "ITX"], 380, 175, [240, 280, 360],
         dims=(230, 485, 470)),
    case("Phanteks", "Phanteks XT Pro Ultra", 990, 8, "Mid Tower", ["E-ATX", "ATX", "mATX", "ITX"], 415, 184, [240, 280, 360],
         dims=(230, 495, 450)),
    case("Jonsbo", "Jonsbo D41 Mesh", 890, 6, "Mid Tower", ["ATX", "mATX", "ITX"], 400, 168, [240, 280, 360], dims=(205, 430, 430)),
    case("Jonsbo", "Jonsbo Z20 White", 790, 7, "Mini Tower", ["mATX", "ITX"], 363, 163, [240], finish="white", dims=(210, 380, 380)),
    case("Lian Li", "Lian Li A3-mATX Wood", 990, 5, "Mini Tower", ["mATX", "ITX"], 415, 165, [240, 280, 360], style="wood",
         dims=(197, 361, 453), new=True),
]
BRANDS.update({"Hyte": "USA", "Phanteks": "Netherlands", "Jonsbo": "China"})
