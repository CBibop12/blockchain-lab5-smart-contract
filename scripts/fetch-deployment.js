// Після розгортання: читає з мережі Sepolia дані транзакції створення контракту і результат greet().
// Використання: node scripts/fetch-deployment.js <адреса контракту> <хеш транзакції>
// Результат — docs/deployment.json (використовується у звіті).
import fs from "node:fs";
import { JsonRpcProvider, Contract, formatEther, formatUnits } from "ethers";

const RPC = process.env.SEPOLIA_RPC ?? "https://ethereum-sepolia-rpc.publicnode.com";
const [address, txHash] = process.argv.slice(2);
if (!address || !txHash) {
  console.error("Використання: node scripts/fetch-deployment.js <адреса контракту> <хеш транзакції>");
  process.exit(1);
}

const build = JSON.parse(fs.readFileSync("build/GreetingContract.json", "utf8"));
const provider = new JsonRpcProvider(RPC, 11155111);
const [tx, receipt, code] = await Promise.all([
  provider.getTransaction(txHash), provider.getTransactionReceipt(txHash), provider.getCode(address),
]);
if (!receipt || receipt.contractAddress?.toLowerCase() !== address.toLowerCase()) {
  throw new Error("Транзакція не створювала контракт за цією адресою");
}
const block = await provider.getBlock(receipt.blockNumber);
const greet = await new Contract(address, build.abi, provider).greet();
const fee = receipt.gasUsed * receipt.gasPrice;
const data = {
  network: "Sepolia (chainId 11155111)",
  contractAddress: receipt.contractAddress,
  txHash,
  from: tx.from,
  blockNumber: receipt.blockNumber,
  timestamp: new Date(block.timestamp * 1000).toISOString(),
  status: receipt.status,
  gasUsed: receipt.gasUsed.toString(),
  gasLimit: tx.gasLimit.toString(),
  gasPriceGwei: formatUnits(receipt.gasPrice, "gwei"),
  feeEth: formatEther(fee),
  constructorArgs: tx.data.slice(build.bytecode.length),
  bytecodeMatches: tx.data.startsWith(build.bytecode),
  deployedCodeMatches: code === build.deployedBytecode,
  greet,
};
fs.writeFileSync("docs/deployment.json", JSON.stringify(data, null, 2));
console.log(JSON.stringify(data, null, 2));
