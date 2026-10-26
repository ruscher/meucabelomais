import { execFileSync } from "node:child_process";
import { cp, mkdir, readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";

const root = process.cwd();
const source = join(root, "assets/brand/source/logo-meu-cabelo-mais.svg");
const vector = join(root, "assets/brand/vector");
const raster = join(root, "assets/brand/raster");
const icons = join(root, "assets/brand/icons");
const publicBrand = join(root, "public/brand");
const deliver = join(root, "deliverables/identidade-vetorial");
await Promise.all([vector, raster, icons, publicBrand, deliver].map((path) => mkdir(path, { recursive: true })));

const original = await readFile(source, "utf8");
const normalized = original
  .replace('width="210mm"', 'width="194mm"')
  .replace('height="297mm"', 'height="215mm"')
  .replace('viewBox="0 0 210 297"', 'viewBox="8 55 194 215"');

const withCss = (svg, css) => svg.replace("<defs", `<style>${css}</style>\n  <defs`);
const monogram = normalized
  .replace('width="194mm"', 'width="167mm"')
  .replace('height="215mm"', 'height="182mm"')
  .replace('viewBox="8 55 194 215"', 'viewBox="8 54 167 182"');

const variants = {
  "logo-principal.svg": normalized,
  "logo-fundo-claro.svg": normalized,
  "logo-fundo-escuro.svg": withCss(normalized, "#g2 path{fill:#c3d4d8!important}"),
  "logo-monocromatico-escuro.svg": withCss(normalized, "#layer1 path,#layer1 text,#layer1 tspan{fill:#17191f!important}"),
  "logo-monocromatico-claro.svg": withCss(normalized, "#layer1 path,#layer1 text,#layer1 tspan{fill:#eeeae2!important}"),
  "logo-uma-cor.svg": withCss(normalized, "#layer1 path,#layer1 text,#layer1 tspan{fill:#000!important}"),
  "monograma-principal.svg": withCss(monogram, "#g2{display:none!important}"),
  "monograma-escuro.svg": withCss(monogram, "#g2{display:none!important}#layer1 path{fill:#17191f!important}"),
  "monograma-claro.svg": withCss(monogram, "#g2{display:none!important}#layer1 path{fill:#eeeae2!important}")
};

for (const [name, svg] of Object.entries(variants)) {
  const target = join(vector, name);
  await writeFile(target, svg);
  await cp(target, join(deliver, name));
}

const render = (input, output, width) => execFileSync("rsvg-convert", ["-w", String(width), input, "-o", output]);
for (const width of [320, 640, 1200, 2400]) {
  const output = join(raster, `logo-principal-${width}.png`);
  render(join(vector, "logo-principal.svg"), output, width);
  execFileSync("magick", [output, "-quality", "86", join(raster, `logo-principal-${width}.webp`)]);
}
for (const width of [128, 256, 512, 1024]) {
  const output = join(raster, `monograma-${width}.png`);
  render(join(vector, "monograma-principal.svg"), output, width);
  execFileSync("magick", [output, "-quality", "86", join(raster, `monograma-${width}.webp`)]);
}

await cp(join(vector, "logo-principal.svg"), join(publicBrand, "logo.svg"));
await cp(join(vector, "logo-monocromatico-claro.svg"), join(publicBrand, "logo-claro.svg"));
await cp(join(vector, "monograma-principal.svg"), join(publicBrand, "monograma.svg"));
await cp(join(raster, "monograma-512.png"), join(publicBrand, "apple-touch-icon.png"));
for (const size of [16, 32, 48]) {
  execFileSync("magick", [join(raster, "monograma-512.png"), "-resize", `${size}x${size}`, join(icons, `favicon-${size}.png`)]);
  await cp(join(icons, `favicon-${size}.png`), join(publicBrand, `favicon-${size}.png`));
}
execFileSync("magick", [join(raster, "monograma-512.png"), "-define", "icon:auto-resize=64,48,32,16", join(icons, "favicon.ico")]);
await cp(join(icons, "favicon.ico"), join(publicBrand, "favicon.ico"));

const index = `# Kit vetorial — Meu Cabelo Mais\n\nGerado a partir do master preservado em \`assets/brand/source/logo-meu-cabelo-mais.svg\`.\n\n- 9 variantes SVG\n- rasterizações PNG/WebP em 320, 640, 1200 e 2400 px\n- monograma em 128, 256, 512 e 1024 px\n- favicon ICO e PNG\n\nOs SVGs da assinatura mantêm os textos editáveis em GFS Didot. A conversão do wordmark em curvas depende de Inkscape/Illustrator e permanece pendente; o monograma já é composto por paths.\n`;
await writeFile(join(deliver, "INDICE.md"), index);
console.log(`${Object.keys(variants).length} variantes vetoriais geradas.`);
