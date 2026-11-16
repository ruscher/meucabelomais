# 03 · Sistema de marca e paleta

Gerado por `node scripts/doc-paleta.mjs` a partir de `src/content/paleta.mjs` — não editar à mão.

## Seis cores oficiais (prescritivas)

| Nome | HEX | RGB | HSL | CMYK FOGRA39* | CMYK FOGRA29* | Papel |
| --- | --- | --- | --- | --- | --- | --- |
| Azul-Petróleo Profundo | `#244050` | 36 · 64 · 80 | 202° 38% 23% | 85 54 39 53 | 85 41 23 62 | Fundo e universo masculino; contraste premium |
| Bronze Acobreado | `#AE7851` | 174 · 120 · 81 | 25° 36% 50% | 27 52 69 16 | 10 45 67 24 | Acabamentos, pontos de atenção, detalhes metálicos |
| Nude Rosado / Areia | `#AC8265` | 172 · 130 · 101 | 25° 30% 54% | 31 47 58 13 | 17 40 53 21 | Apoio e componentes do universo feminino |
| Taupe Acinzentado | `#806A62` | 128 · 106 · 98 | 16° 13% 44% | 47 51 52 24 | 33 44 43 35 | Textos secundários e superfícies de apoio, onde houver contraste |
| Marrom Terracota Suave | `#8A5E4B` | 138 · 94 · 75 | 18° 30% 42% | 39 59 66 27 | 17 53 58 38 | Contrastes quentes, fundos de elementos, detalhes femininos |
| Champagne Claro | `#EAD9C6` | 234 · 217 · 198 | 32° 46% 85% | 11 15 24 0 | 9 13 20 0 | Fundo e universo feminino, áreas de respiro |

\* CMYK indicativo (sRGB → FOGRA39L couché / FOGRA29L não revestido, intenção relativa colorimétrica). Depende de prova de cor. Pantone somente após correspondência validada pelo fornecedor.

## Tons auxiliares derivados (não são cores de marca)

| Fórmula | HEX | Uso |
| --- | --- | --- |
| Champagne + 62% branco | `#F7F1E9` | Fundo off-white do universo feminino |
| Champagne + 30% branco | `#F0E4D7` | Superfícies elevadas, cartões no tema claro |
| Champagne + 28% taupe | `#CCBAAA` | Bordas e divisores no tema claro |
| Petróleo + 38% preto | `#162832` | Fundo mais profundo do universo masculino, sombras |
| Petróleo + 10% champagne | `#384F5C` | Superfícies elevadas no tema azul |
| Petróleo + 22% champagne | `#50626A` | Bordas e divisores no tema azul |
| Bronze + 45% champagne | `#C9A486` | Brilho do metal, links e foco em fundo azul |
| Bronze + 60% terracota | `#98684D` | Sombra do metal |
| Terracota + 18% preto | `#714D3E` | Links e destaques legíveis sobre fundo claro (AA) |
| Taupe + 12% preto | `#715D56` | Texto secundário legível sobre marfim (AA) |
| Champagne + 45% branco | `#F3EAE0` | Brilho máximo do metal champagne |

## Esquemas do logotipo (papel → cor)

| Esquema | Fundo | Letras | C e “Cabelo” | Fio 1 | Fio 2 | Estrelas/filetes | Situação |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Masculino — Azul | `#244050` | `#EAD9C6` | `#AE7851` | `#EAD9C6` | `#AC8265` | `#AE7851` | conceito |
| Feminino — Claro | `#F7F1E9` | `#244050` | `#8A5E4B` | `#AC8265` | `#806A62` | `#AE7851` | conceito |
| Institucional — Bronze | `#EAD9C6` | `#AE7851` | `#AE7851` | `#AC8265` | `#AC8265` | `#AE7851` | conceito |
| Feminino — Tom sobre tom (alternativa) | `#EAD9C6` | `#8A5E4B` | `#AE7851` | `#AC8265` | `#806A62` | `#AE7851` | pendente |

## Acabamentos metálicos (apresentação)

- **Masculino — Azul, metálico editorial**: letra #F3EAE0→#EAD9C6→#D1B095; cobre #C9A486→#AE7851→#98684D; mecha1 #F3EAE0→#EAD9C6→#AC8265; mecha2 #EAD9C6→#AC8265→#8A5E4B; estrela #C9A486→#AE7851; filete #C9A486→#AE7851.
- **Feminino — Claro, metálico editorial**: letra #445863→#244050→#162832; cobre #AE7851→#8A5E4B→#755040; mecha1 #EAD9C6→#AC8265→#806A62; mecha2 #AC8265→#806A62→#8A5E4B; estrela #C9A486→#AE7851; filete #C9A486→#AE7851.

## Tokens semânticos da interface

| Token | Claro | Azul |
| --- | --- | --- |
| `--surface` | `#F7F1E9` | `#244050` |
| `--surface-raised` | `#F0E4D7` | `#384F5C` |
| `--surface-sunken` | `#EAD9C6` | `#162832` |
| `--surface-contrast` | `#244050` | `#EAD9C6` |
| `--text-primary` | `#244050` | `#EAD9C6` |
| `--text-secondary` | `#715D56` | `#BEB7AC` |
| `--text-on-contrast` | `#EAD9C6` | `#244050` |
| `--color-brand-primary` | `#244050` | `#EAD9C6` |
| `--color-brand-accent` | `#8A5E4B` | `#AE7851` |
| `--accent` | `#714D3E` | `#C9A486` |
| `--accent-soft` | `#AC8265` | `#AC8265` |
| `--border` | `#CCBAAA` | `#50626A` |
| `--focus` | `#8A5E4B` | `#C9A486` |
| `--metal` | `#AE7851` | `#AE7851` |
| `--button-bg` | `#244050` | `#EAD9C6` |
| `--button-text` | `#EAD9C6` | `#244050` |
| `--button-hover` | `#162832` | `#F3EAE0` |

## Contraste WCAG 2.2 (calculado)

| Texto | Fundo | Razão | Uso |
| --- | --- | --- | --- |
| Azul-Petróleo Profundo `#244050` | Champagne + 62% branco `#F7F1E9` | 9.72:1 | AAA |
| Azul-Petróleo Profundo `#244050` | Champagne Claro `#EAD9C6` | 7.91:1 | AAA |
| Champagne Claro `#EAD9C6` | Azul-Petróleo Profundo `#244050` | 7.91:1 | AAA |
| Bronze + 45% champagne `#C9A486` | Azul-Petróleo Profundo `#244050` | 4.74:1 | AA |
| Bronze Acobreado `#AE7851` | Azul-Petróleo Profundo `#244050` | 2.91:1 | Somente decorativo |
| Marrom Terracota Suave `#8A5E4B` | Champagne + 62% branco `#F7F1E9` | 4.94:1 | AA |
| Terracota + 18% preto `#714D3E` | Champagne + 62% branco `#F7F1E9` | 6.60:1 | AA |
| Taupe Acinzentado `#806A62` | Champagne + 62% branco `#F7F1E9` | 4.50:1 | AA |
| Taupe + 12% preto `#715D56` | Champagne + 62% branco `#F7F1E9` | 5.50:1 | AA |
| Bronze Acobreado `#AE7851` | Champagne Claro `#EAD9C6` | 2.71:1 | Somente decorativo |
| Nude Rosado / Areia `#AC8265` | Champagne + 62% branco `#F7F1E9` | 3.05:1 | AA grande / gráficos |
| Champagne Claro `#EAD9C6` | Marrom Terracota Suave `#8A5E4B` | 4.02:1 | AA grande / gráficos |
| Champagne + 62% branco `#F7F1E9` | Taupe Acinzentado `#806A62` | 4.50:1 | AA |
| Champagne Claro `#EAD9C6` | Petróleo + 38% preto `#162832` | 11.01:1 | AAA |

## Universos

### Feminino — Claro

Marfim e champagne, petróleo nas letras, terracota e bronze nos acentos. Luz natural, papel texturizado, madeira clara e pedra.

- Materiais: Papel algodão marfim com relevo seco; Hot stamping bronze acetinado; Madeira clara e pedra travertino; Linho e algodão cru.
- Fotografia: Luz natural lateral, textura real dos fios, pele sem retoque excessivo, diversidade de tipos de cabelo e idades adultas.
- Evitar: Rosa genérico, laços, flores decorativas, tipografia cursiva infantil, imagens que sugiram resultado clínico.

### Masculino — Azul

Azul-petróleo profundo como superfície, champagne nas letras, bronze no C e nos metais. Pedra escura, madeira natural, luz arquitetônica.

- Materiais: Cartão petróleo com hot stamping champagne; Bronze escovado; Pedra escura e madeira natural; Sarja e lã em tom petróleo.
- Fotografia: Luz de arquitetura, contraste controlado, ambientes calmos; sem clichês de barbearia, sem pose de força.
- Evitar: Navalhas, caveiras, couro envelhecido, preto absoluto, tipografia pesada ou ‘industrial’.

### Institucional

O bronze é o material comum aos dois universos. A versão institucional em bronze e nude funciona sobre champagne e sobre petróleo, para documentos, comunicados e peças que falam com todas as pessoas.

- **Feminino — Claro**: Peças e canais com atmosfera clara: papelaria, embalagens e ambientes da linha clara.
- **Masculino — Azul**: Peças e canais com atmosfera azul: fachada noturna, linha azul de embalagens, telas escuras.
- **Institucional**: Documentos, contratos, comunicados, eventos, assinatura de e-mail e qualquer peça que represente a empresa como um todo.
- **Navegação**: Os universos são caminhos estéticos, não filtros de gênero: ninguém é direcionado por identidade, e ambos ficam sempre acessíveis.

## Regras gerais

- O vetor é único: universos mudam cor, material e ambiente, nunca a geometria.
- Bronze não é cor de texto (contraste < 3:1 sobre petróleo e champagne).
- Nenhum HEX solto em componentes: usar tokens (`dist/tokens.css`).
- Os universos são caminhos estéticos; a navegação nunca restringe por gênero.
