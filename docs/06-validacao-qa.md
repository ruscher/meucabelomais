# 06 · Validação e QA

Registro do que foi **efetivamente executado** em 16/11/2026, na branch `feat/nova-identidade-mcm`, antes do merge em `main`.
Ambiente: Linux (Manjaro), Node 26, Python 3, ImageMagick 7, Inkscape, Blender 5.2.4 (Cycles CPU), Chrome via Playwright 1.56.

## Resumo

| Item | Método | Comando | Resultado | Limitações | Correção feita |
| --- | --- | --- | --- | --- | --- |
| Fidelidade do vetor | IoU e distância de contorno SVG × PNG de referência, por região | `python3 scripts/auditar_vetor.py` | IoU total **0,932** (monograma 0,937; wordmark 0,985; filetes 0,551); P95 do contorno 1,4 px no monograma | A referência é raster com relevo e brilho; IoU 1,0 não é o objetivo (ver doc 01) | C refeito com duas elipses e fio acobreado como fio da mecha (commit `de46489`) |
| Motores de renderização | Mesmo SVG rasterizado em librsvg, Inkscape e Chromium | `python3 scripts/auditar_vetor.py` | Diferença média de cobertura ≤ 0,0003 | Não inclui Illustrator/CorelDRAW (indisponíveis no ambiente) | — |
| Ativos, paleta e conteúdo | 15 testes de Node (`node:test`) | `npm test` | **15/15 aprovados** | Contraste WCAG calculado sobre os tokens, não sobre fotografias | — |
| Navegação e acessibilidade básica | 14 cenários × 2 projetos (desktop 1440 px, mobile 390 px) no Playwright | `npm run test:e2e` | **28/28 aprovados** | Sem leitor de tela real; foco, teclado, `aria-pressed` e `aria-live` verificados por script | Dois títulos `h1` em /apresentacao/ (capa do slide virou parágrafo estilizado); salto de layout no sumário do manual (imagens locais recebem `width`/`height` no build) |
| Layout responsivo | 6 rotas × 7 viewports (320×640 a 1920×1080): rolagem horizontal, imagens quebradas, erros de console e 404 | `npm run qa` | **42 capturas, 0 problemas** | Capturas só no Chromium | Cabeçalho estourava 27–138 px até 390 px de largura (seletor de universo compactado); amostras de cor do manual em 3–4 colunas fixas passam a 2/1 colunas no celular |
| Sintaxe | `node --check` em todos os scripts e `py_compile` nos Python | `npm run lint` | Sem erros | — | — |
| Tipos | `tsc` sobre JSDoc | `npm run typecheck` | Sem erros | — | — |
| PDFs | Exportação Playwright + contagem de páginas + revisão visual de todas as páginas em folha de contato | `npm run generate:pdf` | Manual **39 páginas** A4; apresentação **26 slides** 16:9; todos os slides de imagem com o mockup correto | Revisão visual humana (por mim), não pré-impressão profissional | Slides “Recepção”, “Landing desktop/mobile” e “Digital” apontavam para a cena errada; escolha agora por slug |
| Mockups 3D | 48 cenas renderizadas com o kit vetorial corrigido; folha de contato e zoom do C no letreiro | `node scripts/generate-mockups.mjs --render` | 48 mockups (16 por bloco), 2000–4000 px, rótulo “simulação conceitual” | Renders CPU; alguns fundos usam fotografia gerada (identificada no inventário) | Re-render total após a correção do C |

## O que não foi testado

- Impressão física, prova de cor e materiais reais (foil, bordado, acrílico): depende de fornecedor (ver doc 04).
- Navegadores Firefox e Safari: não instalados no ambiente.
- Desempenho (Lighthouse/Core Web Vitals): sem script de medição no projeto; imagens têm `srcset`, dimensões e carregamento sob demanda.

## Como repetir

```bash
npm ci
npm run build
npm run lint && npm run typecheck
npm test
npm run test:e2e     # sobe o servidor em :4173 (porta precisa estar livre)
npm run qa           # capturas em assets/screenshots/qa/
npm run generate:pdf && npm run build
```
