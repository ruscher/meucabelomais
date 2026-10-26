# Meu Cabelo Mais

Proposta de identidade da marca **Meu Cabelo Mais**: kit vetorial, manual, apresentação e 32 simulações de aplicação, reunidos em um showroom privado.

![Showroom — página inicial](assets/screenshots/showroom-desktop.png)

| | |
| --- | --- |
| ![Fachada com letras-caixa em aço escovado](deliverables/mockups/01-fachada-diurna.jpg) | ![Letreiro noturno retroiluminado](deliverables/mockups/02-letreiro-noturno.jpg) |
| ![Conjunto de papelaria](deliverables/mockups/27-conjunto-papelaria.jpg) | ![Bordado do monograma em macro](deliverables/mockups/30-bordado-macro.jpg) |

> Todas as aplicações são **simulações conceituais**. Nenhuma representa instalação, produto ou serviço existente. Medidas, materiais e textos legais dependem de validação com a cliente e com fornecedores.

## O que está aqui

| Entrega | Onde |
| --- | --- |
| Showroom (início, aplicações, manual, apresentação, decisões, landing conceito) | `npm run dev` → <http://127.0.0.1:4173> |
| Kit de identidade — 20 SVGs em curvas, PDF/EPS, PNG, ícone e favicons | `deliverables/identidade-vetorial/` |
| Manual de marca A4 (30 p.) + versão leve | `deliverables/brand-book/` |
| Apresentação 16:9 (27 slides) | `deliverables/apresentacao-cliente/` |
| 32 mockups em alta resolução + `inventario.json` (origem, situação, SHA-256) | `deliverables/mockups/` |
| Imagem Open Graph | `deliverables/kit-digital/` |
| Estratégia, especificações e pendências | `docs/` |

Rotas do showroom: `/`, `/aplicacoes/`, `/manual/`, `/apresentacao/`, `/decisoes/`, `/landing-conceito/`. O site não é indexável (`noindex` e `robots.txt`) e não coleta dados.

## Decisões de marca

- **Master preservado**: `assets/brand/source/logo-meu-cabelo-mais.svg`, SHA-256 `329ddae7…11fb`, verificado nos testes.
- **Wordmark em curvas**: contornos do GFS Didot posicionados com o kerning medido no Chromium e conferidos pixel a pixel com o master.
- **Editorial Silver** é a atmosfera recomendada; Deep Signature e Soft Ritual são alternativas com o mesmo logotipo.
- Tipografia: GFS Didot (só wordmark), Bodoni Moda (títulos), Lato (texto) — todas SIL OFL.

## Como as imagens foram feitas

| Origem | Peças |
| --- | --- |
| Render 3D original (Blender/Cycles), logotipo importado dos vetores | letreiros, ambientes, papelaria, embalagens, vestuário, dispositivos |
| Base gerada por IA, sem marca + letras 3D compostas | fachada diurna, recepção |
| Peça gráfica em HTML com os vetores e fontes do projeto | post, story, carrossel, assinatura de e-mail |

Nenhum modelo gerativo desenhou o logotipo. O manifesto `src/data/mockups.json` é a fonte única do catálogo, das legendas, do inventário e dos testes.

## Reproduzir

```bash
npm install
npx playwright install chromium
npm run generate      # kit, mockups (a partir dos renders), site, capturas e PDFs
npm run dev           # showroom em http://127.0.0.1:4173
```

Renderizar novamente as cenas 3D (Blender 5.2; GPU opcional):

```bash
npm run render                                   # todas
node scripts/generate-mockups.mjs --render --only 08-cartao-de-visita
MCM_PERCENT=40 MCM_SAMPLES=64 scripts/render-scene.sh papelaria /tmp/previa.png 08-cartao-de-visita
```

Regenerar as curvas do wordmark (Python 3 + fontTools): `npm run generate:curves`.

## Publicação (Netlify)

`netlify.toml` publica `dist/` com `npm run build:site`, que só precisa de Node: renders, PDFs, diagramas e o ZIP do kit são gerados localmente com `npm run generate` e versionados. Todas as páginas saem com `X-Robots-Tag: noindex`. Quem tiver o link consegue abrir o site; proteção por senha depende do plano do Netlify.

## Verificação

```bash
npm run lint
npm run typecheck
npm test              # integridade do master, kit, manifesto, inventário, PDFs, licenças, conteúdo
npm run test:e2e      # rotas, menu, lightbox, filtros, abas, slides, downloads (desktop e móvel)
npm run qa            # capturas em 6 viewports + overflow, console e recursos quebrados
node scripts/perf.mjs # LCP, CLS e peso por rota (rede local)
```

## Pendências

O que depende da cliente — direção, variantes, tagline, operação, contatos, medidas e revisão jurídica — está em `docs/05-validacao-e-pendencias.md` e na rota `/decisoes/`.
