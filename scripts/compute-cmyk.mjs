// Referências CMYK iniciais por conversão ICC (sRGB → FOGRA39 couché e FOGRA29 não revestido).
// Ponto de partida para a gráfica — não substitui prova de cor no papel e processo reais.
import { execFileSync } from "node:child_process";
import { writeFile } from "node:fs/promises";
import { DERIVADOS, PALETA } from "../src/content/paleta.mjs";

const ICC = process.env.MCM_ICC_DIR || "/usr/share/color/icc/colord"; // perfis do pacote colord
const profiles = { fogra39: `${ICC}/FOGRA39L_coated.icc`, fogra29: `${ICC}/FOGRA29L_uncoated.icc` };
/** @type {Record<string, Record<string, number[]>>} */
const result = {};
for (const { hex } of [...Object.values(PALETA), ...Object.values(DERIVADOS)]) {
  result[hex] = {};
  for (const [key, profile] of Object.entries(profiles)) {
    const out = execFileSync("magick", ["-size", "1x1", `xc:${hex}`, "-profile", `${ICC}/sRGB.icc`, "-intent", "Relative", "-black-point-compensation", "-profile", profile, "-format", "%[fx:round(100*u.c)] %[fx:round(100*u.m)] %[fx:round(100*u.y)] %[fx:round(100*u.k)]", "info:"]).toString().trim();
    result[hex][key] = out.split(" ").map(Number);
  }
}
await writeFile("src/data/cores-cmyk.json", `${JSON.stringify({ metodo: "ImageMagick/LittleCMS, sRGB IEC61966-2.1 → FOGRA39L (couché) e FOGRA29L (não revestido), intenção relativa colorimétrica com compensação de ponto preto.", cores: result }, null, 2)}\n`);
console.log(result);
