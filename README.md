# Лабораторна робота №5. Створення та розгортання смарт-контракту

Простий смарт-контракт `GreetingContract` мовою Solidity 0.8.30, розгорнутий у тестовій мережі
Ethereum Sepolia за допомогою Remix і MetaMask та верифікований на Etherscan.

**Контракт:** [0xb3c12C266afe56a1241b2cFC132899798B9B8B0D](https://sepolia.etherscan.io/address/0xb3c12C266afe56a1241b2cFC132899798B9B8B0D#code)
(Etherscan, Exact Match; також верифіковано в Sourcify і Blockscout)

`greet()` → `Hello, my name is Oleksandr`

Звіт: [report/Звіт_ЛР5.pdf](report/Звіт_ЛР5.pdf) ([DOCX](report/Звіт_ЛР5.docx)).

## Контракт

```solidity
pragma solidity 0.8.30;
contract GreetingContract {
string public greet;
constructor(string memory name) {
require(bytes(name).length > 0, "name can't be empty");
greet = string.concat("Hello, my name is "
, name);
}
}
```

Вихідний код збережено без змін форматування, у тому вигляді, в якому його розгорнуто: хеш
вихідного коду входить до метаданих байт-коду, тож лише такий файл дає точний збіг.

## Структура

```
contracts/            myFirstContract.sol — розгорнутий контракт
scripts/compile.js    компіляція solc 0.8.30 (без оптимізації, EVM prague)
scripts/encode-args.js        ABI-кодування аргументу конструктора для Etherscan
scripts/fetch-deployment.js   дані розгортання і виклик greet() з мережі Sepolia
test/                 модульні тести на локальній EVM (@ethereumjs/evm)
build/                ABI і байт-код
docs/                 дані розгортання, вивід компіляції і тестів
screenshots/          скриншоти кроків роботи
tools/                генерація звіту (python-docx), експорт PDF
report/               звіт DOCX і PDF
```

## Запуск

```bash
npm install
npm run compile                     # компіляція
npm test                            # 5 тестів
node scripts/encode-args.js Oleksandr
node scripts/fetch-deployment.js 0xb3c12C266afe56a1241b2cFC132899798B9B8B0D \
  0x2c43cd50fc76253a1a27335a756d665668537bd856f647ee49cfe0f8d74e14c7
```
