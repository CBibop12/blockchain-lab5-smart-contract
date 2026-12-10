"""Генерація звіту з лабораторної роботи №5 (DOCX).

Дані: скриншоти в screenshots/ (імена — у STEPS), дані розгортання в docs/deployment.json
(scripts/fetch-deployment.js), вивід компіляції і тестів у docs/, код — contracts/ і scripts/.
Поки скриншоту чи даних немає, у звіт вставляється підсвічена заглушка.
"""

from __future__ import annotations

import json
from pathlib import Path

from docx.shared import Pt
from PIL import Image

from docx_report import Report, title_page

ROOT = Path(__file__).resolve().parent.parent
SHOTS, DOCS = ROOT / "screenshots", ROOT / "docs"
OUT = ROOT / "report" / "Звіт_ЛР5.docx"
REPO_URL = "https://github.com/CBibop12/blockchain-lab5-smart-contract"
TOPIC = "Створення та розгортання смарт-контракту"
NAME = "Oleksandr"


def read(name: str) -> str:
    return (DOCS / name).read_text()


def deployment() -> dict:
    f = DOCS / "deployment.json"
    return json.loads(f.read_text()) if f.exists() else {}


def shot(r: Report, stem: str, caption: str, width_cm: float = 15.0, max_h_cm: float = 11.0):
    """Скриншот screenshots/<stem>.(png|jpg) із підписом; ширину зменшено, щоб висота ≤ max_h_cm."""
    files = sorted(SHOTS.glob(f"{stem}.*"))
    if not files:
        r.p(f"[[Скриншот {stem}: {caption}]]", align="center", indent=False)
        return
    with Image.open(files[0]) as im:
        w, h = im.size
    width = min(width_cm, max_h_cm * w / h)
    r.figure(files[0].name, caption, width_cm=round(width, 1))


def val(d: dict, key: str) -> str:
    return str(d[key]) if key in d else f"[[{key}]]"


# --------------------------------------------------------------------------
# Зміст
# --------------------------------------------------------------------------

def goal(r: Report):
    r.h1("Мета роботи")
    r.p("Створити простий смарт-контракт мовою Solidity, розгорнути його в тестовій мережі "
        "Ethereum Sepolia та верифікувати вихідний код контракту в оглядачі блоків Etherscan.")
    r.p(f"Код контракту, допоміжні скрипти (компіляція, ABI-кодування аргументу конструктора, "
        f"читання даних розгортання з мережі), модульні тести і цей звіт розміщено в репозиторії "
        f"{REPO_URL}.")


def theory(r: Report):
    r.h1("Хід роботи", new_page=False)
    r.h2("1. Короткі теоретичні відомості")
    r.p("Смарт-контракт — програма, що зберігається в блокчейні Ethereum і виконується "
        "віртуальною машиною Ethereum (EVM) на кожному вузлі мережі. Контракт має власну адресу, "
        "стан (змінні в постійному сховищі) і функції. Розгортання контракту — це транзакція без "
        "одержувача, поле даних якої містить байт-код ініціалізації (конструктор) і "
        "ABI-кодовані аргументи конструктора; результатом виконання є код контракту, який "
        "записується за новою адресою. Кожна операція EVM коштує газ, який оплачується в ETH.")
    r.p("Sepolia — тестова мережа Ethereum з тими самими правилами консенсусу (Proof-of-Stake), "
        "що й основна мережа, але її монети не мають ринкової вартості й видаються безкоштовно "
        "через крани (faucet). MetaMask — гаманець у вигляді розширення браузера, що зберігає "
        "ключі облікового запису і підписує транзакції; Remix IDE — браузерне середовище для "
        "написання, компіляції та розгортання контрактів; Etherscan — оглядач блоків, у якому "
        "можна верифікувати контракт, тобто опублікувати вихідний код і довести, що його "
        "компіляція дає саме той байт-код, що записаний у мережі.")


def step_wallet(r: Report):
    r.h2("2. Створення акаунту MetaMask")
    r.p("Встановлено розширення MetaMask для браузера, створено гаманець і обліковий запис "
        "Account 1 (рисунок 1). Нова версія MetaMask є мультимережевою: один обліковий запис має "
        "адреси в різних мережах, причому для всіх мереж, сумісних з Ethereum (зокрема Sepolia), "
        "адреса однакова — 0xaBa34Bf65B6f1c5a5bfcb8a8Cd9d1FcF2da75B09 (рисунок 2). Тестові мережі "
        "ввімкнено в налаштуваннях MetaMask, а мережу Sepolia обрано для сайту Remix (див. розділ 6).")
    shot(r, "00_metamask_home", "Головний екран MetaMask після створення облікового запису", max_h_cm=10)
    shot(r, "02_metamask_account", "Адреси облікового запису в мережах", max_h_cm=10)


def step_faucet(r: Report):
    r.h2("3. Отримання тестових монет")
    r.p("Адресу облікового запису введено на сторінці крана Google Cloud Web3 "
        "(https://cloud.google.com/application/web3/faucet/ethereum/sepolia), який надіслав "
        "на неї 0,05 Sepolia ETH (рисунок 3). Надходження коштів підтверджують баланс 0,050 ETH "
        "у Remix (рисунок 6) і вхідна транзакція Transfer на Etherscan (рисунок 11).")
    shot(r, "03_faucet", "Отримання 0,05 Sepolia ETH у крані", max_h_cm=8)


def step_code(r: Report):
    r.h2("4. Код смарт-контракту")
    r.p("У Remix IDE (https://remix.ethereum.org, нова адреса — https://app.remix.live) створено "
        "файл myFirstContract.sol з кодом контракту GreetingContract (лістинг 1, рисунок 4).")
    par = r.p("Лістинг 1 – Контракт GreetingContract (myFirstContract.sol)", align="left",
              indent=False, keep_next=True)
    par.paragraph_format.space_before = Pt(6)
    r.code((ROOT / "contracts" / "myFirstContract.sol").read_text(), size=10)
    r.p("Директива pragma фіксує версію компілятора 0.8.30. Контракт має одну змінну стану "
        "greet типу string; модифікатор public змушує компілятор автоматично створити "
        "однойменну функцію-getter greet() (селектор 0xcfae3217), тож прочитати привітання може "
        "будь-хто без транзакції. Конструктор виконується один раз під час розгортання: "
        "require перевіряє, що ім'я не порожнє (інакше транзакція скасовується з повідомленням "
        "«name can't be empty»), а string.concat (доступна з Solidity 0.8.12) формує рядок "
        "привітання і записує його в сховище контракту.")
    shot(r, "05_remix_code", "Файл myFirstContract.sol у Remix IDE", max_h_cm=9)


def step_compile(r: Report):
    r.h2("5. Компіляція")
    r.p("Файл скомпільовано в Remix компілятором Solidity 0.8.30+commit.73712a01 без оптимізації "
        "(рисунок 5). Спочатку Remix запропонував новішу версію 0.8.34, і компіляція завершилася "
        "помилкою: директива pragma solidity 0.8.30 допускає лише версію 0.8.30.")
    shot(r, "06_remix_compile", "Компіляція контракту в Remix", max_h_cm=9)
    r.p("Для перевірки той самий код скомпільовано локально компілятором solc-js тієї ж "
        "версії (npm run compile). Компіляція успішна; компілятор лише попереджає про відсутній "
        "рядок SPDX-License-Identifier, що узгоджується з типом ліцензії No License, обраним "
        "під час верифікації. Результат наведено в таблиці 1.")
    out = read("compile_output.txt")
    size = out.split("Розмір байт-коду розгортання: ")[1].split("\n")[0]
    rows = [
        ("Компілятор", "0.8.30+commit.73712a01, оптимізацію вимкнено"),
        ("EVM-версія за замовчуванням", out.split("EVM-версія: ")[1].split("\n")[0]),
        ("ABI: конструктор", "constructor(string name), nonpayable"),
        ("ABI: функції", "greet() returns (string), view, селектор 0xcfae3217"),
        ("Розмір байт-коду", size),
    ]
    r.table(["Параметр", "Значення"], rows, [5.5, 11.0], "Результат компіляції контракту")


def step_deploy(r: Report, d: dict):
    r.h2("6. Розгортання в мережі Sepolia")
    r.p("MetaMask під'єднано до Remix: у вкладці Deploy & Run Transactions обрано середовище, "
        "через яке нова версія Remix (2.6) під'єднує гаманець (WalletConnect; у попередніх версіях — "
        "Injected Provider – MetaMask), і підтверджено під'єднання в MetaMask. Спочатку MetaMask "
        "надав сайту основну мережу Ethereum (мітка Main (1)), тому для сайту app.remix.live мережу "
        "перемкнено на Sepolia. Після цього Remix відобразив мережу Sepolia (11155111) і обліковий "
        "запис з балансом 0,050 ETH (рисунок 6).")
    shot(r, "07_remix_environment", "Remix, під'єднаний до MetaMask у мережі Sepolia", width_cm=16.5, max_h_cm=9.5)
    r.p(f"У поле аргументу конструктора name введено ім'я «{NAME}» і натиснуто Deploy "
        "(рисунок 7). MetaMask показав запит «Deploy a contract» з мережею Sepolia і оцінкою "
        "комісії 0,0017 SepoliaETH; транзакцію підтверджено (рисунок 8).")
    shot(r, "08_remix_deploy", "Розгортання контракту з аргументом конструктора", max_h_cm=12)
    shot(r, "09_metamask_confirm", "Підтвердження транзакції розгортання в MetaMask", max_h_cm=10)
    r.p("Під час розгортання був увімкнений параметр Verify Contract on Explorers, тому Remix "
        "після розгортання автоматично надіслав код на верифікацію в Sourcify і Blockscout. Деталі "
        "транзакції Remix відкриває в оглядачі Blockscout: на рисунку 9 видно адресу контракту, "
        "параметри компіляції і декодований аргумент конструктора name = Oleksandr.")
    shot(r, "10_blockscout_details", "Деталі розгорнутого контракту в Blockscout", max_h_cm=13)
    r.p("Дані розгортання, прочитані з мережі скриптом scripts/fetch-deployment.js, наведено в "
        "таблиці 2.")
    rows = [
        ("Мережа", "Sepolia (chainId 11155111)"),
        ("Адреса контракту", val(d, "contractAddress")),
        ("Хеш транзакції", val(d, "txHash")),
        ("Відправник", val(d, "from")),
        ("Номер блоку", val(d, "blockNumber")),
        ("Час блоку (UTC)", val(d, "timestamp").replace("T", " ").replace(".000Z", "")),
        ("Використано газу", val(d, "gasUsed")),
        ("Ціна газу, Gwei", val(d, "gasPriceGwei")),
        ("Комісія, Sepolia ETH", val(d, "feeEth")),
    ]
    r.table(["Параметр", "Значення"], rows, [4.6, 11.9], "Дані розгортання контракту",
            font_size=9.5, mono_cols=(1,))
    if d:
        ok = d.get("bytecodeMatches") and d.get("deployedCodeMatches")
        r.p(("Байт-код у транзакції розгортання і код, записаний за адресою контракту, повністю "
             "збігаються з результатом локальної компіляції того самого файлу компілятором 0.8.30 "
             "без оптимізації з EVM-версією за замовчуванням (prague). Отже, контракт у мережі "
             "відповідає наведеному вихідному коду, а для верифікації слід обрати саме ці "
             "налаштування.") if ok else "[[Байт-код не збігся з локальною компіляцією]]")


def step_check(r: Report, d: dict):
    r.h2("7. Перевірка роботи контракту в Remix")
    r.p("У розділі Deployed Contracts натиснуто кнопку greet. Виклик view-функції виконується "
        f"локально вузлом без транзакції й газу і повертає рядок «{d.get('greet', 'Hello, my name is ' + NAME)}» "
        "(рисунок 10).")
    shot(r, "11_remix_greet", "Виклик функції greet() у Remix", max_h_cm=8)


def step_verify(r: Report, d: dict):
    addr = d.get("contractAddress", "[[адреса]]")
    r.h2("8. Верифікація контракту на Etherscan")
    r.p("Контракт знайдено на https://sepolia.etherscan.io за адресою облікового запису: "
        "у списку транзакцій видно вхідну транзакцію крана (0,05 ETH) і транзакцію Contract "
        "Creation (рисунок 11).")
    shot(r, "12_etherscan_transactions", "Транзакції облікового запису на Etherscan", max_h_cm=9)
    r.p("На сторінці контракту обрано Verify and Publish. Параметри верифікації наведено в "
        "таблиці 3; вони збігаються з параметрами, з якими контракт скомпільовано в Remix, що "
        "підтверджено локальною компіляцією (розділ 6).")
    rows = [
        ("Тип компілятора", "Solidity (Single file)"),
        ("Версія компілятора", "v0.8.30+commit.73712a01"),
        ("Ліцензія", "No License (None)"),
        ("Оптимізація", "No"),
        ("EVM-версія", "default (prague)"),
        ("Вихідний код", "вміст myFirstContract.sol з Remix без змін"),
        ("Аргументи конструктора", "ABI-кодування рядка «Oleksandr» (таблиця 4)"),
    ]
    r.table(["Параметр", "Значення"], rows, [5.0, 11.5], "Параметри верифікації на Etherscan")
    r.p("Вихідний код потрібно вставити без змін: хеш вихідного коду входить до метаданих, "
        "які компілятор дописує в кінець байт-коду, тож навіть інше форматування дасть інший "
        "байт-код. Аргумент конструктора передається у вигляді ABI-кодування (таблиця 4), "
        "отриманого скриптом scripts/encode-args.js (той самий результат дає https://abi.hashex.org). "
        "Рядок string — динамічний тип, тому кодування складається з трьох 32-байтових слів: "
        "зсуву даних, довжини рядка в байтах і самих байтів UTF-8, доповнених нулями. Саме це "
        "значення Blockscout виділив з транзакції розгортання (рисунок 9).")
    words = read("encode_output.txt").split("ABI-кодування (32-байтові слова):\n")[1].split("\n\n")[0]
    words = [w.split(": ")[1] for w in words.strip().splitlines()]
    meaning = ["Зсув початку даних рядка: 0x20 = 32 байти",
               f"Довжина рядка: {int(words[1], 16)} байт",
               f"Байти «{NAME}» в UTF-8, доповнені нулями"]
    r.table(["Слово", "Значення (hex)", "Зміст"], [(str(i), w, m) for i, (w, m) in enumerate(zip(words, meaning))],
            [1.3, 9.6, 5.6], "ABI-кодування аргументу конструктора", font_size=8.5, mono_cols=(1,))
    r.p("Приклад у методичних вказівках (слова …20, …04, 6e616d65…) є кодуванням рядка "
        "«name» з чотирьох символів, а не імені, переданого конструктору; це перевірено "
        "модульним тестом. Для верифікації потрібне кодування саме того значення, з яким "
        "розгорнуто контракт.")
    r.p("Etherscan скомпілював наданий код, отримав байт-код і ABI, що збігаються з даними в "
        "мережі (рисунок 12), і позначив контракт як верифікований з повним збігом (Exact Match).")
    shot(r, "14_etherscan_verified", "Результат верифікації контракту на Etherscan", max_h_cm=7)
    r.p(f"Посилання на розгорнутий і верифікований контракт: "
        f"https://sepolia.etherscan.io/address/{addr}#code", align="left")


def step_read(r: Report, d: dict):
    r.h2("9. Читання контракту")
    r.p("Після верифікації на вкладці Contract → Read Contract сторінки Etherscan з'являється "
        "інтерфейс, побудований за опублікованим ABI, з функцією greet (0xcfae3217). Виклик цієї "
        "функції не створює транзакції: вузол виконує код контракту локально (eth_call) і "
        "повертає значення змінної стану. Той самий виклик виконано скриптом "
        f"scripts/fetch-deployment.js через публічний RPC-вузол мережі Sepolia; результат — "
        f"«{d.get('greet', '[[greet]]')}», що збігається з результатом у Remix (рисунок 10).")


def step_tests(r: Report):
    r.h2("10. Локальне тестування")
    r.p("Додатково контракт перевірено модульними тестами (npm test) на локальній EVM "
        "(@ethereumjs/evm), без витрат газу в мережі. Тести наведено в таблиці 5, вивід — у "
        "додатку Б.")
    rows = [
        ("Компіляція", "Версія 0.8.30+commit.73712a01, ABI містить конструктор і greet() з селектором 0xcfae3217"),
        ("Розгортання", "greet() повертає «Hello, my name is …» для «Mariia», «Oleksandr», «Олександр»"),
        ("Порожнє ім'я", "Розгортання скасовується (revert) з повідомленням «name can't be empty»"),
        ("Приклад з методички", "Наведене кодування збігається з ABI-кодуванням рядка «name»"),
        ("ABI-кодування", "Зсув 0x20, довжина в байтах UTF-8 (кирилиця — 2 байти на літеру), доповнення нулями"),
    ]
    r.table(["Тест", "Що перевіряється"], rows, [3.6, 12.9], "Модульні тести", font_size=10.5)
    passed = sum(1 for l in read("test_output.txt").splitlines() if l.startswith("✔"))
    r.p(f"Результат: пройдено {passed} тестів із {len(rows)}.")


def conclusions(r: Report, d: dict):
    addr = d.get("contractAddress", "[[адреса]]")
    r.h1("Висновки")
    r.p("У лабораторній роботі створено, розгорнуто і верифіковано смарт-контракт мовою Solidity.")
    r.p("1. Контракт GreetingContract зберігає рядок привітання, сформований конструктором з "
        "переданого імені; автоматично згенерований getter greet() дає змогу читати його без "
        "транзакцій, а require не допускає розгортання з порожнім іменем.")
    fee = f" і коштувало {d['feeEth']} Sepolia ETH ({d['gasUsed']} одиниць газу)" if d else ""
    r.p(f"2. Контракт розгорнуто в тестовій мережі Sepolia за допомогою Remix і MetaMask за "
        f"адресою {addr}; розгортання стало однією транзакцією{fee}.")
    r.p("3. Верифікація на Etherscan (Exact Match) пов'язала опублікований вихідний код з байт-кодом у "
        "мережі. Для неї потрібні ті самі параметри компіляції (версія, оптимізація) і "
        "ABI-кодовані аргументи конструктора; приклад кодування з методичних вказівок "
        "відповідає рядку «name», тому для власного імені кодування обчислено окремо.")
    r.p("4. Робота контракту підтверджена викликом greet() у Remix і безпосередньо з мережі, "
        "а також модульними тестами на локальній EVM. Remix додатково автоматично верифікував "
        "контракт у Sourcify і Blockscout.")


def sources(r: Report):
    r.h1("Список використаних джерел")
    items = [
        "Solidity Documentation, v0.8.30. URL: https://docs.soliditylang.org/en/v0.8.30/ "
        "(дата звернення: 10.12.2026).",
        "Contract ABI Specification // Solidity Documentation. URL: "
        "https://docs.soliditylang.org/en/v0.8.30/abi-spec.html (дата звернення: 10.12.2026).",
        "Remix IDE Documentation. URL: https://remix-ide.readthedocs.io (дата звернення: 10.12.2026).",
        "Ethereum Networks: Sepolia // ethereum.org. URL: "
        "https://ethereum.org/en/developers/docs/networks/ (дата звернення: 10.12.2026).",
        "Etherscan: Verifying Contracts. URL: https://docs.etherscan.io/contract-verification "
        "(дата звернення: 10.12.2026).",
        "Buterin V. Ethereum: A Next-Generation Smart Contract and Decentralized Application "
        "Platform. 2014. URL: https://ethereum.org/en/whitepaper/ (дата звернення: 10.12.2026).",
        "Antonopoulos A. M., Wood G. Mastering Ethereum: Building Smart Contracts and DApps. "
        "Sebastopol : O'Reilly Media, 2018. 424 p.",
        "ДСТУ 3008:2015. Інформація та документація. Звіти у сфері науки і техніки. "
        "Структура та правила оформлення. Київ : ДП «УкрНДНЦ», 2016. 31 с.",
    ]
    for i, t in enumerate(items, 1):
        r.p(f"{i}. {t}")


def appendix_code(r: Report):
    r.h1("Додаток А")
    r.p("Допоміжні скрипти", align="center", indent=False, bold=True, space_after=6)
    for i, (file, title) in enumerate([
        ("scripts/compile.js", "Компіляція контракту solc 0.8.30"),
        ("scripts/encode-args.js", "ABI-кодування аргументу конструктора"),
        ("scripts/fetch-deployment.js", "Читання даних розгортання з мережі Sepolia"),
    ], 1):
        par = r.p(f"Лістинг А.{i} – {title} ({file})", align="left", indent=False, keep_next=True)
        par.paragraph_format.space_before = Pt(10)
        r.code((ROOT / file).read_text(), size=8)


def appendix_tests(r: Report):
    r.h1("Додаток Б")
    r.p("Результати запуску модульних тестів", align="center", indent=False, bold=True, space_after=6)
    r.code(read("test_output.txt"), size=8)


def main():
    d = deployment()
    r = Report(SHOTS, OUT)
    title_page(r, 5, TOPIC, gap_bottom=4)
    goal(r)
    theory(r)
    step_wallet(r)
    step_faucet(r)
    step_code(r)
    step_compile(r)
    step_deploy(r, d)
    step_check(r, d)
    step_verify(r, d)
    step_read(r, d)
    step_tests(r)
    conclusions(r, d)
    sources(r)
    appendix_code(r)
    appendix_tests(r)
    r.save()
    missing = [s for s in STEPS if not list(SHOTS.glob(f"{s}.*"))]
    print(f"Звіт збережено: {OUT.relative_to(ROOT)}; бракує скриншотів: {len(missing)}, "
          f"дані розгортання: {'є' if d else 'немає'}")


STEPS = ["00_metamask_home", "02_metamask_account", "03_faucet", "05_remix_code", "06_remix_compile",
         "07_remix_environment", "08_remix_deploy", "09_metamask_confirm", "10_blockscout_details",
         "11_remix_greet", "12_etherscan_transactions", "14_etherscan_verified"]

if __name__ == "__main__":
    main()
