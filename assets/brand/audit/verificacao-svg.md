# Verificação do SVG — nova identidade MCM

Gerado por `python3 scripts/auditar_vetor.py` (não editar à mão).

## Master

- Arquivo: `assets/brand/source/mcm-master-ajustado.svg` — SHA-256 `d90a45d7258901f9766a9ea67e3d40d29f84c2dc8e21c5131d69f9e5a0278361`.
- SVG ajustado à mão no Inkscape (curvas do C, dos fios e do wordmark aprovadas). É a fonte única da geometria:
  `python3 scripts/importar_master_svg.py` grava `assets/brand/vector/mcm-partes.json`, de onde sai todo o kit.
- Cores e gradientes do arquivo de origem não são copiados: o kit aplica a paleta oficial por papel.

## Fidelidade de silhueta (kit × master)

| Região | IoU | Distância mediana do contorno (px) | Distância P95 (px) |
| --- | --- | --- | --- |
| monograma + mecha + estrela | 1.000 | 0.00 | 0.00 |
| wordmark | 0.999 | 0.00 | 0.00 |
| filetes + estrela inferior | 1.000 | 0.00 | 0.00 |
| **Total** | **1.000** | | |

Leitura: 1,000 seria coincidência pixel a pixel; o resíduo é antisserrilhado de borda. Ver `nova-logo-comparacao.png`
(vermelho = só no master; azul = só no kit) e `nova-logo-zoom.png`.

Para registro, a silhueta do kit coincide 0.474 (IoU) com o PNG conceitual original (`assets/brand/source/nova-logo-mcm-referencia.png`): a diferença é o redesenho aprovado — wordmark em três palavras, pingo do “i” redondo, C e fios redesenhados.

## Motores de renderização independentes

| Motor A | Motor B | Diferença média de cobertura | Pixels com diferença > 25% |
| --- | --- | --- | --- |
| librsvg (rsvg-convert) | Inkscape 1.x | 0.0000 | 0.000% |
| librsvg (rsvg-convert) | Chromium/Chrome (Playwright) | 0.0002 | 0.000% |
| Inkscape 1.x | Chromium/Chrome (Playwright) | 0.0002 | 0.000% |

Diferenças residuais concentram-se no antisserrilhado das bordas; nenhum motor perde ou acrescenta formas.

## Integridade dos arquivos

- 56 SVGs verificados em `assets/brand/vector/`.
- Com raster embutido, link externo, texto/fonte ou filtro/recorte: **0**.
- Todos validados com `xmllint --noout` durante a geração.

| Arquivo | Paths | Segmentos Bézier/retos | Tamanho |
| --- | --- | --- | --- |
| `mcm-feminino-claro.svg` | 15 | 312 | 11 KB |
| `mcm-flat-uma-cor.svg` | 15 | 312 | 11 KB |
| `mcm-horizontal-masculino-azul.svg` | 12 | 300 | 11 KB |
| `mcm-icone-masculino-azul.svg` | 6 | 79 | 3 KB |
| `mcm-institucional.svg` | 15 | 312 | 11 KB |
| `mcm-masculino-azul-metalico.svg` | 15 | 312 | 13 KB |
| `mcm-masculino-azul.svg` | 15 | 312 | 11 KB |
| `mcm-master-contornos.svg` | 15 | 312 | 11 KB |
| `mcm-master-editavel.svg` | 15 | 312 | 13 KB |
| `mcm-monograma.svg` | 7 | 83 | 3 KB |
| `mcm-wordmark.svg` | 5 | 217 | 7 KB |

## Limitações declaradas

- O wordmark está em curvas no master; não existe versão com texto vivo (não depende de fonte instalada).
- A referência clara enviada pela cliente (`nova-logo-mcm-referencia-clara.png`) orientou só as cores do universo claro.
