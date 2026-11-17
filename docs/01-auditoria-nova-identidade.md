# 01 · Auditoria da nova identidade

## Arquivos recebidos (16/11/2026)

| Arquivo no projeto | Origem | SHA-256 | Uso |
| --- | --- | --- | --- |
| `assets/brand/source/nova-logo-mcm-referencia.png` | kit `nova-logo-mcm.png` (= `logo-escuro-meumaiscabelo.png`, mesmo hash) | `4571d56c…7b49486` | **Master visual** da geometria |
| `assets/brand/source/nova-logo-mcm-referencia-clara.png` | `logo-clara-meumaiscabelo.png`, enviada pela cliente | `770b1535…ee5beb9` | Referência de **cor** do universo claro |
| `assets/brand/source/mcm-master-ajustado.svg` | `mcm-masculino-azul-metalico-com-fundo.svg` ajustado à mão no Inkscape (16/11/2026, 22h10) | `d90a45d7…0278361` | **Master da geometria** (substitui a vetorização automática) |
| `assets/brand/source/paleta-oficial.png` | `paleta-oficial.png` | `761ea844…7848b0a` | Seis HEX prescritivos |
| `assets/brand/source/paleta-vertical-para-consulta.png` | `paleta-vertical-para-consulta.png` | `85b26973…20e8` | Consulta (mesmos HEX) |

Os PNGs ficam arquivados sem edição. O prompt e o LEIA-ME do kit estão em `material/referencias-v2/`.

## Leitura da referência

- **Raster 1254 × 1254 px**, fundo azul-petróleo texturizado (cenário, não faz parte da marca), sombra projetada, brilho e relevo metálico.
- **Monograma M–C–M**: dois Ms didones de alto contraste com serifas finas e longas; o C central, maior e acobreado, sobrepõe-se ao M direito. A haste esquerda desse M aparece **dentro** do bojo do C.
- **Mecha**: o terminal superior do C sobe como um fio acobreado até o topo; dois fios champagne cruzam o C em diagonal, da direita superior até abaixo do monograma, separados por sulcos escuros.
- **Estrela superior** de quatro pontas, côncava, no eixo do conjunto.
- **Wordmark “MeuCabeloMais”**: serifado, fino, palavras unidas visualmente; “Cabelo” em cobre; pingo do “i” em losango.
- **Ornamento**: dois filetes afilados e uma segunda estrela, centrados.

## Limitações e ambiguidades da fonte

| Ponto | Situação | Decisão |
| --- | --- | --- |
| Bordas sob a mecha | A sombra do relevo “come” as bordas do C e do M direito | Bojo do C refeito com duas elipses ajustadas aos trechos limpos (60°–286°), contínuo sob a mecha e recortado por ela com sulco constante; M fechado localmente |
| Junção em “Y” do C | Braço do C, ponta que sobe e tira acobreada se encontram | Junção e ponta mantidas do traçado (já limpas); a tira acobreada virou o **fio acobreado**, o fio mais externo da mecha, à frente dos fios champagne |
| Fios da mecha | Ranhuras de relevo irregulares dentro de cada fio | Cada fio reconstruído como faixa lisa (eixo suavizado + largura contínua) |
| Filetes | Brilho dobra a espessura aparente | Redesenhados como fusos de 4,6 px (ref.), mais finos que o halo |
| Estrelas | Serrilhado no tamanho original | Construção geométrica ajustada (IoU 0,956 e 0,943) |
| Versão clara da cliente | Outra geração da mesma ideia, proporções diferentes (IoU 0,13 contra a escura) | Usada apenas para cores do universo claro |
| Escala | Wordmark com ~100 px de versal na referência | Traçado em superamostragem 4× com limiar subpixel |

## Master ajustado à mão (16/11/2026)

A vetorização automática do PNG (seções acima) serviu de ponto de partida. Sobre ela, as curvas foram
ajustadas à mão no Inkscape, e esse SVG passou a ser a **fonte única da geometria**:

| Elemento | Mudança no master |
| --- | --- |
| C | Bojo e ponta que sobe redesenhados; o C é cortado onde os fios passam (sem sobreposição) |
| Mecha | Dois fios (o fio acobreado separado deixou de existir), afastados ~2 px do C e entre si |
| M direito | Haste interna ao bojo do C como peça própria; recortes onde os fios passam |
| Wordmark | “Meu Cabelo Mais” em três palavras com espaço, desenho serifado novo, pingo do “i” redondo |
| Estrelas e filetes | Reposicionados no eixo do conjunto |

`python3 scripts/importar_master_svg.py` lê o master (sem transformações, coordenadas no quadro 1254 × 1254),
converte cada path para comandos absolutos e grava `assets/brand/vector/mcm-partes.json`. As cores e gradientes do
arquivo de origem não são copiados: o kit aplica a paleta oficial por papel (letra, cobre, fio, estrela, filete).

## Resultado medido

- IoU de silhueta kit × master: **1,000** no total (monograma 1,000; wordmark 0,999; filetes 1,000).
- librsvg, Inkscape e Chromium: 0,000% de pixels com diferença acima de 25%.
- Para registro: kit × PNG conceitual = 0,47 — é o tamanho do redesenho, não um erro.
- Fios × letras: nenhuma sobreposição; folga mínima de 1,95 px (C) a 4,2 px (haste do M). As versões em uma cor
  continuam legíveis e o 3D extruda cada peça sem interferência.
- Detalhes e painéis: `assets/brand/audit/verificacao-svg.md`, `nova-logo-comparacao.png`, `nova-logo-zoom.png`.

O desenho final do master ainda depende do aceite da cliente (doc 05).
