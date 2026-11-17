# MeuCabeloMais — nova identidade MCM

Rebranding da marca **Meu Cabelo Mais**: a nova logomarca (monograma M–C–M atravessado por uma mecha), recebida em PNG, vetorizada e ajustada à mão como **master vetorial** e aplicada em **dois universos da mesma marca** — **Feminino — Claro** e **Masculino — Azul** — além de uma assinatura institucional em bronze. Showroom privado, manual, apresentação, landing conceitual e simulações de aplicação.

![Showroom — universo azul](assets/screenshots/showroom-desktop.png)

> Todas as aplicações são **simulações conceituais**. Nenhuma representa instalação, produto ou serviço existente. Medidas, materiais, textos e dados de contato dependem de validação com a cliente e com fornecedores.

## O que está aqui

| Entrega | Onde |
| --- | --- |
| Master SVG ajustado, referência original (sem edição) e paleta | `assets/brand/source/` |
| Geometria importada do master (paths por peça) | `assets/brand/vector/mcm-partes.json` |
| Kit vetorial — 56 SVGs, PDF/EPS, PNG, ícones | `assets/brand/vector/`, `deliverables/identidade-vetorial/` |
| Evidência de fidelidade kit × master (IoU, três motores) | `assets/brand/audit/` |
| Showroom, manual e apresentação web | `npm run dev` → <http://127.0.0.1:4173> |
| Manual A4 e apresentação 16:9 | `deliverables/brand-book/`, `deliverables/apresentacao-cliente/` |
| Aplicações + inventário (universo, origem, SHA-256) | `deliverables/mockups/` |
| Kits por universo (ZIP) | `dist/downloads/` após o build |
| Documentação | `docs/01` a `docs/06` |
| Identidade anterior | tag git `identidade-v1` e `archive/identidade-v1/` |

Rotas: `/`, `/aplicacoes/`, `/manual/`, `/apresentacao/`, `/decisoes/` (aprovação e pendências), `/landing-conceito/`. O seletor **Claro / Azul** no topo troca o universo e fica lembrado no navegador. O site não é indexável e não coleta dados.

## Decisões

- **Paleta oficial**: `#244050` `#AE7851` `#AC8265` `#806A62` `#8A5E4B` `#EAD9C6`. Tons de fundo, borda e brilho são derivados com fórmula registrada (`src/content/paleta.mjs`). Componentes usam só tokens semânticos.
- **Mesmo vetor em todas as versões** (verificado por teste): os universos mudam cor, material e ambiente.
- **Master único**: a geometria vem de `assets/brand/source/mcm-master-ajustado.svg`. Para mudar uma curva, edite o master e rode `npm run generate:vector && npm run generate:brand` — ver `docs/01-auditoria-nova-identidade.md`.
- Tipografia de apoio: Bodoni Moda (títulos) e Lato (texto), SIL OFL, servidas localmente. O wordmark é desenho próprio em curvas.

## Reproduzir

```bash
npm install
npx playwright install chromium        # opcional: sem ele, os scripts usam o Google Chrome instalado
npm run generate:vector                # master SVG → mcm-partes.json (Python 3, sem dependências)
npm run generate:brand                 # kit vetorial + auditoria
npm run render                         # cenas 3D (Blender 5.2 no PATH ou MCM_BLENDER=/caminho/blender)
npm run generate                       # mockups, site, capturas, PDFs e docs
npm run dev
```

Blender usado neste projeto: 5.2.4 oficial em `~/.local/opt/blender-5.2.4-linux-x64/` (fora do repositório).

## Verificação

```bash
npm run lint && npm run typecheck
npm test              # hashes, SVG vetorial, mesma geometria, HEX, contraste, manifesto, PDFs, kits, legado
npm run test:e2e      # rotas, seletor de universo, menu, lightbox, filtros, slides, downloads, landing
npm run qa            # capturas em 7 viewports (320–1920) + overflow, console e recursos quebrados
python3 scripts/auditar_vetor.py
```

Resultados da última execução: `docs/06-validacao-qa.md`.

## Pendências

O que depende da cliente — aprovação do master vetorial e das versões, grafia, segmento, contatos, medidas e revisão jurídica — está em `docs/05-aprovacao-cliente-e-pendencias.md` e na rota `/decisoes/`.
