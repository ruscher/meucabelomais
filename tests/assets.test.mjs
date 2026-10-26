import { test } from "node:test";
import assert from "node:assert/strict";
import { readdir, readFile } from "node:fs/promises";
import { createHash } from "node:crypto";

test("master preservado por hash", async () => {
  const [source, copy] = await Promise.all([readFile("material/logo-meu-cabelo-mais.svg"), readFile("assets/brand/source/logo-meu-cabelo-mais.svg")]);
  const hash = (buffer) => createHash("sha256").update(buffer).digest("hex");
  assert.equal(hash(source), hash(copy));
  assert.equal(hash(copy), "329ddae76900ba22e8f888f5e8cb507822444db386c5ea5b748316e08a1911fb");
});

test("catálogo contém 24 mockups finais", async () => {
  const files = (await readdir("deliverables/mockups")).filter((file) => file.endsWith(".png"));
  assert.equal(files.length, 24);
});

test("kit contém nove variantes SVG", async () => {
  const files = (await readdir("assets/brand/vector")).filter((file) => file.endsWith(".svg"));
  assert.equal(files.length, 9);
});
