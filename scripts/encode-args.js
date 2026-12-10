// ABI-кодування аргументу конструктора (string name) для верифікації на Etherscan.
// Використання: node scripts/encode-args.js "Oleksandr"
import { fileURLToPath } from "node:url";
import { AbiCoder } from "ethers";

export function encodeName(name) {
  return AbiCoder.defaultAbiCoder().encode(["string"], [name]).slice(2);
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const name = process.argv[2] ?? "Oleksandr";
  const hex = encodeName(name);
  console.log(`Аргумент конструктора name = "${name}"`);
  console.log("ABI-кодування (32-байтові слова):");
  hex.match(/.{64}/g).forEach((w, i) => console.log(`  ${String(i).padStart(2)}: ${w}`));
  console.log(`\nДля Etherscan (одним рядком):\n${hex}`);
}
