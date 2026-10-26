# Plano de entrega — versão 2.0

## Auditoria inicial (outubro de 2026)

Estado encontrado no `main`: showroom estático com 4 rotas, 24 mockups, manual (29 p.) e deck (18 p.) em PDF, kit com 9 SVGs. Master íntegro (SHA-256 `329ddae7…11fb`).

### Críticos

- **Fachada diurna ilegível**: “Meu” e “Mais” em azul-marinho sobre a testeira escura. Causa: a variante “fundo escuro” só recoloria a estrela (`#g2 path`), não o texto.
- **Wordmark dependente de fonte** em todos os SVGs (`<text>` GFS Didot); fornecedores sem a fonte veriam outra tipografia.
- **Variantes por CSS `!important`** dentro do SVG: frágil em Illustrator, plotters e importadores 3D.
- **Mockups chapados**: logo raster colado sem material, perspectiva ou sombra coerente; camiseta e nécessaire como formas vetoriais planas; sacola, caixa e frasco usando a mesma foto com o logo reposicionado; fachada noturna = foto diurna escurecida.

### Importantes

- Site renderizado apenas por JavaScript (`innerHTML`), sem HTML real; `robots.txt` permitindo indexação de um showroom privado.
- Apresentação web exibia mockups sem relação com o título de cada capítulo.
- Manual com o mesmo bloco “Aplicar / Validar” em quase todas as páginas; sem grade, proteção medida, reduções testadas ou exemplos de uso incorreto.
- Fonte de texto declarada (Inter) não carregada; TTFs completas (~600 KB) servidas na web.
- Teste de catálogo preso a exatamente 24 arquivos; lightbox sem navegação nem retorno de foco.

### Opcionais

- Kit sem PDF/EPS para fornecedores, sem assinatura horizontal nem ícone de app.
- Ausência de padrão gráfico, CMYK de referência e guia de contraste.

## O que foi feito

1. **Marca**: wordmark em curvas (posições medidas no Chromium, contornos via fontTools, diferença residual só de antialiasing); 18 variantes limpas + ícone; PDF/EPS; correção da versão para fundo escuro.
2. **Imagens**: pipeline Blender/Cycles com o logotipo importado dos vetores; letras 3D reais compostas sobre as bases de IA; cenas de papelaria, embalagens, ambientes, vestuário e dispositivos; peças digitais em HTML. Tudo dirigido por `src/data/mockups.json`.
3. **Manual e deck**: conteúdo único em `src/content/`, exportado para PDF a partir das mesmas páginas da web.
4. **Web**: páginas pré-renderizadas, design system, rotas `/decisoes/` e `/landing-conceito/`, noindex.
5. **QA**: testes por manifesto, e2e de interação, QA visual em 6 viewports.

## Pipeline

```text
outline-wordmark → generate-brand → render (Blender/HTML) → generate-mockups
→ build-diagrams → build-site → capture-ui → export-pdfs → build-site
```

Stack mantida: HTML/CSS/JS estáticos, scripts Node, Playwright; Python (fontTools) só para gerar as curvas; Blender só para renders.
