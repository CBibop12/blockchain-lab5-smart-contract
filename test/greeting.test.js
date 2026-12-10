// Тести контракту на локальній EVM (@ethereumjs/evm): розгортання, виклик greet(), відхилення
// порожнього імені, ABI-кодування аргументу конструктора.
import { test } from "node:test";
import assert from "node:assert/strict";
import { createEVM } from "@ethereumjs/evm";
import { Address, hexToBytes, bytesToHex } from "@ethereumjs/util";
import { Interface } from "ethers";
import { compile } from "../scripts/compile.js";
import { encodeName } from "../scripts/encode-args.js";

const build = compile();
const iface = new Interface(build.abi);
const deployer = new Address(hexToBytes("0x8dd4680b00000000000000000000000000b753c0"));

async function deploy(evm, name) {
  const data = hexToBytes(build.bytecode + encodeName(name));
  return evm.runCall({ caller: deployer, data, gasLimit: 3_000_000n });
}

async function callGreet(evm, address) {
  const res = await evm.runCall({ caller: deployer, to: address, data: hexToBytes(iface.encodeFunctionData("greet")),
                                  gasLimit: 100_000n });
  return iface.decodeFunctionResult("greet", bytesToHex(res.execResult.returnValue))[0];
}

test("Контракт компілюється solc 0.8.30, ABI містить конструктор і getter greet()", () => {
  assert.match(build.compiler, /^0\.8\.30\+commit\.73712a01/);
  assert.deepEqual(build.abi.map((e) => e.type).sort(), ["constructor", "function"]);
  assert.equal(build.methodIdentifiers["greet()"], "cfae3217");
});

test("Розгортання з іменем: greet() повертає «Hello, my name is <ім'я>»", async () => {
  for (const name of ["Mariia", "Oleksandr", "Олександр"]) {
    const evm = await createEVM();
    const res = await deploy(evm, name);
    assert.equal(res.execResult.exceptionError, undefined);
    assert.ok(res.createdAddress);
    assert.equal(await callGreet(evm, res.createdAddress), `Hello, my name is ${name}`);
  }
});

test("Порожнє ім'я: розгортання відхиляється з повідомленням «name can't be empty»", async () => {
  const evm = await createEVM();
  const res = await deploy(evm, "");
  assert.equal(res.execResult.exceptionError?.error, "revert");
  const reason = iface.parseError(bytesToHex(res.execResult.returnValue));
  assert.equal(reason.name, "Error");
  assert.equal(reason.args[0], "name can't be empty");
});

test("ABI-кодування аргументу збігається з прикладом з методички (рядок \"name\")", () => {
  const fromManual = "0000000000000000000000000000000000000000000000000000000000000020" +
                     "0000000000000000000000000000000000000000000000000000000000000004" +
                     "6e616d6500000000000000000000000000000000000000000000000000000000";
  assert.equal(encodeName("name"), fromManual);
});

test("ABI-кодування: зсув 0x20, довжина в байтах UTF-8, дані доповнені нулями до 32 байт", () => {
  const hex = encodeName("Oleksandr");
  const words = hex.match(/.{64}/g);
  assert.equal(words.length, 3);
  assert.equal(BigInt("0x" + words[0]), 32n);
  assert.equal(BigInt("0x" + words[1]), 9n);
  assert.equal(Buffer.from(words[2], "hex").toString("utf8").replace(/\0+$/, ""), "Oleksandr");
  assert.equal(BigInt("0x" + encodeName("Олександр").slice(64, 128)), 18n); // кирилиця — 2 байти на літеру
});
