# Especificações de produção

## Identidade

- **Master**: `assets/brand/source/logo-meu-cabelo-mais.svg`, intocado (SHA-256 `329ddae76900ba22e8f888f5e8cb507822444db386c5ea5b748316e08a1911fb`).
- **Curvas**: `assets/brand/vector/logo-curvas.svg` substitui cada `<text>` do master por `<path>` com os contornos do GFS Didot. Posições por glifo medidas no Chromium (HarfBuzz, com kerning e `letter-spacing` do arquivo); contornos via fontTools (`scripts/outline-wordmark.mjs`). Verificação: RMSE 1,9% na página inteira e 0,06% dos pixels acima de 25% de tolerância — apenas suavização de borda, em librsvg e em Chromium.
- **Versão editável** com texto vivo mantida em `logo-editavel-texto.svg` (requer GFS Didot instalada).
- **Uma cor**: usa só a face do monograma (camada `path103`); as camadas de relevo (sombra, meio-tom, brilho) não entram, para não engrossar a silhueta em gravação, bordado ou recorte.
- **Para 3D**: a estrela do “Mais” é importada como polígono de 160 pontos (`estrela-poligono-3d.json`), porque o importador SVG do Blender preenche errado os segmentos de comprimento zero do path original. Os vetores entregues não mudam.

## Proporções

- Módulo **x** = altura das maiúsculas do wordmark (0,689 × corpo).
- Assinatura ≈ 9,6x × 10x; monograma ≈ 8,7x; respiro monograma–nome ≈ 0,23x (do master).
- Área de proteção: **1x** recomendado; **0,5x** mínimo absoluto.

## Redução (testada em tela)

| Versão | Tela | Impressão (a provar) |
| --- | --- | --- |
| Assinatura vertical | 80 px de altura | 25 mm |
| Assinatura horizontal | 140 px de largura | 35 mm |
| Monograma (face) | 16 px | 6 mm |

## Cor

Referências CMYK calculadas por ICC (sRGB → FOGRA39 couché e FOGRA29 não revestido, relativa colorimétrica com compensação de ponto preto) em `src/data/cores-cmyk.json`. São ponto de partida, não substituem prova. Nenhuma correspondência Pantone é declarada; prata metálica é escolhida por amostra física.

## Processos e arquivos

| Processo | Arquivo do kit | Validar com o fornecedor |
| --- | --- | --- |
| Hot stamping, relevo seco, clichê | `pdf/logo-uma-cor-preto.pdf`, `pdf/monograma-uma-cor-preto.pdf` | Detalhes < 0,3 mm, prova no substrato |
| Letras-caixa e placas | `pdf/assinatura-horizontal-carvao.pdf` + desenho técnico | Espessura, afastadores, fixação, elétrica, normas locais |
| Bordado | `svg/monograma-uma-cor-preto.svg` | Digitalização, vazados, largura mínima de linha |
| Vinil, jateado, recorte | `svg/logo-uma-cor-*.svg` | Sem gradientes; menores contraformas |
| Impressão em cores | `pdf/logo-principal.pdf` | Perfil ICC do processo e prova de cor |

Medidas indicadas nos mockups (ex.: letras de aço com 30–40 mm de espessura, afastadores de 25 mm; cartão 90 × 50 mm em algodão 600 g/m²) são **sugestões de linguagem**, não especificações aprovadas.

## Checklist por peça

Formato final e tolerâncias · sangria 3 mm e área segura 5 mm · substrato, gramatura e acabamento · perfil de cor · arquivo em curvas · prova física · quantidade e prazo · aprovação assinada.

Nenhum arquivo do kit é arte-final de produção. A pasta `deliverables/producao/` não foi criada porque não há medidas, textos legais nem provas aprovadas.
