# 06 · Validação e QA

Registro do que foi **efetivamente executado** na branch `feat/nova-identidade-mcm`, antes do merge em `main`. Última rodada: 17/11/2026, após importar o master SVG ajustado à mão.
Ambiente: Linux (Manjaro), Node 26, Python 3, ImageMagick 7, Inkscape, Blender 5.2.4 (Cycles na GPU AMD Radeon RX 9060 XT via HIP), Chrome via Playwright 1.56.

## Resumo

| Item | Método | Comando | Resultado | Limitações | Correção feita |
| --- | --- | --- | --- | --- | --- |
| Fidelidade do vetor | IoU kit gerado × master SVG ajustado (`assets/brand/source/mcm-master-ajustado.svg`), por região | `npm run generate:vector && python3 scripts/auditar_vetor.py` | IoU total **1,000** (monograma 1,000; wordmark 0,999; filetes 1,000). IoU contra o PNG antigo (0,47) fica só como registro | O master é a fonte; cores do arquivo de origem são substituídas pela paleta oficial por papel | Geometria passou a vir do master (`scripts/importar_master_svg.py`); grade de construção alargada para caber o X |
| Motores de renderização | Mesmo SVG rasterizado em librsvg, Inkscape e Chromium | `python3 scripts/auditar_vetor.py` | Diferença média de cobertura ≤ 0,0003 | Não inclui Illustrator/CorelDRAW (indisponíveis no ambiente) | — |
| Ativos, paleta e conteúdo | 15 testes (hash do master, IoU ≥ 0,99) de Node (`node:test`) | `npm test` | **15/15 aprovados** | Contraste WCAG calculado sobre os tokens, não sobre fotografias | — |
| Navegação e acessibilidade básica | 14 cenários × 2 projetos (desktop 1440 px, mobile 390 px) no Playwright | `npm run test:e2e` | **28/28 aprovados** | Sem leitor de tela real; foco, teclado, `aria-pressed` e `aria-live` verificados por script | Dois títulos `h1` em /apresentacao/ (capa do slide virou parágrafo estilizado); salto de layout no sumário do manual (imagens locais recebem `width`/`height` no build) |
| Layout responsivo | 6 rotas × 7 viewports (320×640 a 1920×1080): rolagem horizontal, imagens quebradas, erros de console e 404 | `npm run qa` | **42 capturas, 0 problemas** | Capturas só no Chromium | Cabeçalho estourava 27–138 px até 390 px de largura (seletor de universo compactado); amostras de cor do manual em 3–4 colunas fixas passam a 2/1 colunas no celular |
| Sintaxe | `node --check` em todos os scripts e `py_compile` nos Python | `npm run lint` | Sem erros | — | — |
| Tipos | `tsc` sobre JSDoc | `npm run typecheck` | Sem erros | — | — |
| PDFs | Exportação Playwright + contagem de páginas + revisão visual de todas as páginas em folha de contato | `npm run generate:pdf` | Manual **39 páginas** A4; apresentação **26 slides** 16:9; todos os slides de imagem com o mockup correto | Revisão visual humana (por mim), não pré-impressão profissional | Slides “Recepção”, “Landing desktop/mobile” e “Digital” apontavam para a cena errada (escolha por slug); legenda do slide 9 sobre a divisa das metades ganhou selo marfim (contraste no fundo azul) |
| Mockups 3D | 48 cenas renderizadas com o master ajustado; folhas de contato por bloco | `node scripts/generate-mockups.mjs --render` | 48 mockups (16 por bloco), 2000–4000 px, rótulo “simulação conceitual” | Alguns fundos usam fotografia gerada (identificada no inventário) | Re-render total com o master novo; a01–a09 na CPU, demais na GPU (~2 min/cena). `lib.py` agora exige GPU HIP e só usa CPU com `MCM_ALLOW_CPU=1` |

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
