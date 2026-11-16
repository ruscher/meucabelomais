# 04 · Especificações de produção

Todas as peças físicas são **simulações conceituais** até haver medidas, fornecedor e aprovação. Os valores abaixo são pontos de partida para orçamento.

## Arquivos por processo

| Processo | Arquivo do kit (`deliverables/identidade-vetorial/`) | Observações |
| --- | --- | --- |
| Tela / web | `svg/mcm-masculino-azul.svg`, `svg/mcm-feminino-claro.svg`, `png/*-2400.png` | PNG transparente; não converter para JPEG com fundo |
| Offset | `pdf/mcm-master-contornos.pdf`, `pdf/mcm-feminino-claro.pdf`, `pdf/mcm-masculino-azul.pdf` | CMYK indicativo em `docs/03`; prova de cor obrigatória |
| Hot stamping | `pdf/mcm-flat-uma-cor.pdf`, `eps/mcm-flat-uma-cor.eps` | Foil bronze ou champagne; monograma ≥ 12 mm; assinatura ≥ 40 mm |
| Relevo seco | `pdf/mcm-flat-uma-cor.pdf` | Filetes e pontas da mecha ≥ 0,3 mm na escala final |
| Bordado | `svg/mcm-monograma-uma-cor-preto.svg` | Digitalização profissional; monograma ≥ 25 mm; teste de ponto |
| Vinil de recorte | `svg/mcm-uma-cor-branco.svg`, `svg/mcm-uma-cor-preto.svg` | Testar descolagem das estrelas e pontas da mecha |
| Letra-caixa / metal | `pdf/mcm-horizontal-uma-cor-preto.pdf`, `pdf/mcm-master-contornos.pdf` | Espessura mínima de chapa nas pontas; projeto executivo |
| Gravação a laser | `svg/mcm-monograma-uma-cor-preto.svg` | Validar profundidade por material |
| Favicon / app | `png/icone-masculino-azul-512.png`, `png/icone-feminino-claro-512.png`, `favicon.ico` | Símbolo reduzido, sem estrela |

## Tamanhos mínimos

| Elemento | Tela | Impresso |
| --- | --- | --- |
| Assinatura vertical | 160 px de largura | 35 mm |
| Assinatura horizontal | 160 px | 40 mm |
| Monograma com estrela | 48 px | 12 mm |
| Símbolo reduzido | 16–47 px | — |
| Bordado do monograma | — | 25 mm de altura |

## Área de proteção

1 X ao redor da assinatura, sendo X a altura do “M” de “Meu” (≈ 15,9% da altura da assinatura vertical). Diagrama: `public/brand/diagramas/protecao.svg`.

## Papelaria (proposta)

| Peça | Formato | Papel | Acabamento |
| --- | --- | --- | --- |
| Cartão de visita | 90 × 50 mm | 600 g/m² algodão marfim (claro) / cartão petróleo tingido (azul) | Hot stamping bronze ou champagne no monograma |
| Papel timbrado | A4 | 120 g/m² | Offset 1–2 cores; margens 20 mm |
| Envelope | DL 220 × 110 mm | 120 g/m² | Monograma no fecho |
| Pasta | 230 × 310 mm (fechada) | 350 g/m² | Bolso interno, faca a definir |
| Cartão de agendamento / agradecimento | 100 × 70 mm | 400 g/m² | Uma cor |

## Dados que NÃO podem ser inventados

Endereço, telefone, WhatsApp, e-mail, nomes e cargos da equipe, redes sociais, CNPJ em uso público, registros profissionais, preços, nomes de produtos e qualquer informação regulatória. Em todas as peças eles aparecem como `[a definir]` ou equivalente.

## Cor

- Pantone: nenhuma correspondência é sugerida. Escolher com o fornecedor sobre prova física e registrar em `docs/05`.
- Gradiente metálico não existe em produção: substituir por foil, pintura metálica ou bronze escovado real.
- Ver `docs/03-sistema-de-marca-e-paleta.md` para HEX, RGB, HSL e CMYK indicativo.
