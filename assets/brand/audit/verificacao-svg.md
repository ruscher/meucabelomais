# Verificação do SVG — nova identidade MCM

Gerado por `python3 scripts/auditar_vetor.py` (não editar à mão).

## Referência

- Arquivo: `assets/brand/source/nova-logo-mcm-referencia.png` — SHA-256 `4571d56cd3b5081b4b9e6e9a61feccf597b5d12c5988eb7970483c2657b49486`.
- A referência é um raster 1254 × 1254 px com relevo, brilho, sombra projetada e textura de fundo.
- A silhueta de comparação usa o mesmo limiar da vetorização (L* > 36 após desfoque de 0,6 px).

## Fidelidade de silhueta (SVG × referência)

| Região | IoU | Distância mediana do contorno (px) | Distância P95 (px) |
| --- | --- | --- | --- |
| monograma + mecha + estrela | 0.950 | 0.00 | 1.40 |
| wordmark | 0.985 | 0.00 | 0.00 |
| filetes + estrela inferior | 0.551 | 1.00 | 2.00 |
| **Total** | **0.940** | | |

Leitura: IoU 1,0 seria coincidência pixel a pixel. As diferenças remanescentes vêm de decisões documentadas —
sulcos de ~1,6 px entre a mecha e as letras (na referência são sombras), fios da mecha reconstruídos como faixas lisas
(a referência tem ranhuras de relevo), estrelas e filetes redesenhados geometricamente — e do halo de brilho da referência.
Ver `nova-logo-comparacao.png` (vermelho = só na referência; azul = só no SVG) e `nova-logo-zoom.png`.

Estrelas (ajuste geométrico, IoU com a silhueta): superior 0.956, inferior 0.943.

## Motores de renderização independentes

| Motor A | Motor B | Diferença média de cobertura | Pixels com diferença > 25% |
| --- | --- | --- | --- |
| librsvg (rsvg-convert) | Inkscape 1.x | 0.0000 | 0.000% |
| librsvg (rsvg-convert) | Chromium/Chrome (Playwright) | 0.0003 | 0.000% |
| Inkscape 1.x | Chromium/Chrome (Playwright) | 0.0003 | 0.000% |

Diferenças residuais concentram-se no antisserrilhado das bordas; nenhum motor perde ou acrescenta formas.

## Integridade dos arquivos

- 56 SVGs verificados em `assets/brand/vector/`.
- Com raster embutido, link externo, texto/fonte ou filtro/recorte: **0**.
- Todos validados com `xmllint --noout` durante a geração.

| Arquivo | Paths | Segmentos Bézier/retos | Tamanho |
| --- | --- | --- | --- |
| `mcm-feminino-claro.svg` | 24 | 1066 | 46 KB |
| `mcm-flat-uma-cor.svg` | 24 | 1066 | 46 KB |
| `mcm-horizontal-masculino-azul.svg` | 21 | 1054 | 45 KB |
| `mcm-icone-masculino-azul.svg` | 6 | 573 | 24 KB |
| `mcm-institucional.svg` | 24 | 1066 | 46 KB |
| `mcm-masculino-azul-metalico.svg` | 24 | 1066 | 48 KB |
| `mcm-masculino-azul.svg` | 24 | 1066 | 46 KB |
| `mcm-master-contornos.svg` | 24 | 1066 | 46 KB |
| `mcm-master-editavel.svg` | 24 | 1066 | 48 KB |
| `mcm-monograma.svg` | 7 | 577 | 25 KB |
| `mcm-wordmark.svg` | 14 | 477 | 21 KB |

## Limitações declaradas

- Não é uma cópia literal: um único PNG com efeitos de luz não define a geometria exata de cada curva. O SVG é uma
  reconstrução fiel da silhueta, com refinamentos óticos explícitos (acima), sujeita à aprovação da cliente.
- A referência clara enviada pela cliente (`nova-logo-mcm-referencia-clara.png`) é outra geração da mesma ideia, com
  proporções diferentes; ela orientou as cores do universo claro, não a geometria.
- O wordmark é traçado da própria referência (não há fonte equivalente licenciada); por isso não existe versão com texto vivo.
