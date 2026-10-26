# Meu Cabelo Mais

Sistema de identidade premium com landing page, showroom, manual interativo, catálogo de aplicações, PDFs e kit de marca.

![Preview da landing page](assets/screenshots/landing-desktop.png)

## Abrir

Showroom privado publicado: https://meu-cabelo-mais-brand.sharpbasil132.chatgpt.site

```bash
npm install
npx playwright install chromium
npm run generate
npm run dev
```

- Landing: `http://localhost:4173/`
- Apresentação: `http://localhost:4173/apresentacao/`
- Manual: `http://localhost:4173/manual/`
- Aplicações: `http://localhost:4173/aplicacoes/`

## Entregáveis

- Master preservado: `assets/brand/source/logo-meu-cabelo-mais.svg`
- Kit vetorial: `deliverables/identidade-vetorial/`
- 24 mockups PNG: `deliverables/mockups/`
- Manual PDF: `deliverables/brand-book/manual-meu-cabelo-mais.pdf`
- Apresentação PDF: `deliverables/apresentacao-cliente/apresentacao-meu-cabelo-mais.pdf`
- Kit digital: `deliverables/kit-digital/`

## Verificação

```bash
npm run lint
npm run typecheck
npm test
npm run test:e2e
npm run build
```

## Licenças e origem

GFS Didot e Bodoni Moda foram fornecidas com SIL Open Font License em `material/`. As imagens-base em `assets/photography/generated/` foram geradas por IA para este projeto; a marca foi aplicada depois por composição. O master SVG é propriedade do cliente e foi preservado sem alteração.

Dados comerciais e produção física ainda dependem das validações descritas em `docs/05-validacao-e-pendencias.md`.
