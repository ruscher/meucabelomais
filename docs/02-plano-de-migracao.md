# 02 · Plano de migração (v1 → nova marca MCM)

## Preservação do legado

- Tag git anotada **`identidade-v1`** no último commit da identidade anterior.
- `archive/identidade-v1/logo-meu-cabelo-mais.svg` (SHA-256 `329ddae7…11fb`) + `MANIFESTO.md` com o hash de cada arquivo substituído e os comandos de recuperação.
- Nada foi duplicado: kit, renders e PDFs antigos são recuperáveis pela tag (`git checkout identidade-v1 -- <caminho>`).

## O que mudou

| Área | Antes | Agora |
| --- | --- | --- |
| Master | SVG do monograma em crescente | Master SVG ajustado à mão (`assets/brand/source/mcm-master-ajustado.svg` → `scripts/importar_master_svg.py` → `mcm-partes.json`). A vetorização do PNG (`scripts/vetorizar_referencia.py`) fica como histórico |
| Kit | 20 SVGs | 56 SVGs por universo + PDF/EPS/PNG/ícones (`scripts/generate-brand.mjs`) |
| Cor | Prata/carvão (Editorial Silver) | Seis HEX oficiais + derivados rastreáveis (`src/content/paleta.mjs`) |
| Site | Uma atmosfera, três rotas visuais | Tokens semânticos, seletor Claro/Azul, landing com hero 50/50 |
| Manual / deck | v2.0 | Reescritos para a nova marca |
| Mockups | 32, marca antiga | Re-renderizados por universo (cenas Blender existentes parametrizadas) |
| Auditoria | — | `scripts/auditar_vetor.py` (kit × master: IoU, contorno, três motores) |

## Pipeline preservado

Node + Blender + Playwright continuam. Ajustes de ambiente:

- `scripts/lib/browser.mjs`: usa o Chromium do Playwright ou, se ausente, o Google Chrome instalado (`MCM_BROWSER_CHANNEL`).
- `scripts/lib/zip.py`: ZIP determinístico sem depender do binário `zip`.
- `scripts/compute-cmyk.mjs`: diretório de perfis ICC configurável (`MCM_ICC_DIR`).
- Blender 5.2.4 em `~/.local/opt` (não versionado); ver README para o caminho.

## Rotas

Mantidas: `/`, `/aplicacoes/`, `/manual/`, `/apresentacao/`, `/decisoes/` (agora “Aprovação e pendências”), `/landing-conceito/`. Downloads: os nomes antigos `kit-identidade-…zip` e `manual-…-leve.pdf` foram substituídos pelos kits por universo.

## Ordem de execução

1. `npm run generate:vector` (`scripts/importar_master_svg.py`) → geometria a partir do master SVG.
2. `npm run generate:brand` → kit.
3. `python3 scripts/auditar_vetor.py` → evidências.
4. `npm run render` (Blender) → `npm run generate:mockups`.
5. `npm run build` → `node scripts/capture-ui.mjs` → `npm run generate:pdf` → `npm run build`.
6. `npm test`, `npm run test:e2e`, `npm run qa`.
