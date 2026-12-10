// Компіляція контракту компілятором solc 0.8.30 (ті самі налаштування, що й у Remix за замовчуванням:
// оптимізація вимкнена). Результат — build/GreetingContract.json (ABI, байт-код, метадані).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import solc from "solc";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
export const SOURCE_FILE = "myFirstContract.sol";
export const CONTRACT = "GreetingContract";

export function compile() {
  const source = fs.readFileSync(path.join(ROOT, "contracts", SOURCE_FILE), "utf8");
  const input = {
    language: "Solidity",
    sources: { [SOURCE_FILE]: { content: source } },
    settings: {
      optimizer: { enabled: false, runs: 200 },
      outputSelection: { "*": { "*": ["abi", "evm.bytecode.object", "evm.deployedBytecode.object",
                                       "evm.methodIdentifiers", "metadata"] } },
    },
  };
  const output = JSON.parse(solc.compile(JSON.stringify(input)));
  const errors = (output.errors || []).filter((e) => e.severity === "error");
  if (errors.length) {
    throw new Error(errors.map((e) => e.formattedMessage).join("\n"));
  }
  const c = output.contracts[SOURCE_FILE][CONTRACT];
  return {
    compiler: solc.version(),
    warnings: (output.errors || []).filter((e) => e.severity === "warning").map((e) => e.formattedMessage.trim()),
    abi: c.abi,
    bytecode: "0x" + c.evm.bytecode.object,
    deployedBytecode: "0x" + c.evm.deployedBytecode.object,
    methodIdentifiers: c.evm.methodIdentifiers,
    evmVersion: JSON.parse(c.metadata).settings.evmVersion,
  };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const r = compile();
  fs.mkdirSync(path.join(ROOT, "build"), { recursive: true });
  fs.writeFileSync(path.join(ROOT, "build", `${CONTRACT}.json`), JSON.stringify(r, null, 2));
  console.log(`Компілятор: ${r.compiler}`);
  console.log(`EVM-версія: ${r.evmVersion}`);
  for (const w of r.warnings) console.log(`Попередження:\n${w}`);
  console.log(`ABI: ${JSON.stringify(r.abi)}`);
  console.log(`Функції: ${JSON.stringify(r.methodIdentifiers)}`);
  console.log(`Розмір байт-коду розгортання: ${(r.bytecode.length - 2) / 2} байт, ` +
              `коду контракту: ${(r.deployedBytecode.length - 2) / 2} байт`);
  console.log(`Збережено: build/${CONTRACT}.json`);
}
