# Briefing e direção

## Estado encontrado (primeira versão)

- Repositório Git sem commits, em `main`, com a pasta `material/` não rastreada.
- Master localizado em `material/logo-meu-cabelo-mais.svg` e copiado sem alteração para `assets/brand/source/logo-meu-cabelo-mais.svg`.
- SHA-256 dos dois arquivos: `329ddae76900ba22e8f888f5e8cb507822444db386c5ea5b748316e08a1911fb`.
- SVG A4 (`210 × 297 mm`, `viewBox 0 0 210 297`), uma camada, 5 paths, 3 textos, 11 gradientes e 24 stops; sem filtros ou imagens incorporadas.
- Textos editáveis: “Meu”, “Cabelo” e “Mais”, todos em GFS Didot. O monograma é composto por paths.
- A arte ocupa somente parte da prancheta. Os derivados normalizam o `viewBox`; o master permanece intacto.
- Fontes fornecidas: GFS Didot e Bodoni Moda, ambas acompanhadas por SIL Open Font License.
- Ferramentas disponíveis: Node 24, npm 12, ImageMagick, librsvg, Blender e Python. Inkscape não está instalado. O wrapper Chromium do sistema está quebrado; a validação web usa Chromium do Playwright.
- A renderização intrínseca foi comparada entre Chromium 141 e librsvg em canvas equivalente: RMSE normalizado `0,01637`; não houve clipping ou perda de texto visível. As diferenças residuais são de antialiasing/renderização tipográfica.

## Evolução 2.0

A segunda etapa partiu do repositório publicado (24 mockups, manual e deck em PDF) e priorizou qualidade sobre volume: wordmark em curvas, correção da versão para fundo escuro, renders 3D com o logotipo vetorial real, manual e apresentação reconstruídos a partir de um conteúdo único, e um showroom pré-renderizado. Inkscape continua ausente; as curvas foram geradas com Chromium + fontTools. Blender 5.2 (Cycles, GPU AMD via HIP) passou a renderizar as cenas.

## Premissas

O tipo de operação não foi confirmado. “Meu Cabelo Mais Ltda.”, o CNPJ `69.781.073/0001-64` e o domínio `meucabelomais.com.br` foram informados em `material/info.txt`; telefone, e-mail, endereço, profissionais, serviços e credenciais não foram fornecidos.

## Direção recomendada

**Editorial Silver** combina as cores originais da marca com uma paleta de suporte extraída da referência de produto fornecida: carvão, azul-pervinca metálico, prata, azul-gelo e pérola quente. As rotas **Deep Signature** e **Soft Ritual** são atmosferas alternativas do mesmo sistema, não novos logotipos.

A referência cromática está arquivada em `assets/brand/audit/palette/referencia-produtos.jpg`. Ela orienta apenas temperatura, contraste e proporção de cor; marca, layout, textos e elementos próprios do produto fotografado não são reproduzidos.

As imagens-base de fachada, recepção e retrato foram geradas por IA para este projeto, sem marcas ou textos; o logotipo verdadeiro entra depois, como letras 3D renderizadas a partir do SVG. As demais cenas são renders 3D originais (Blender) ou peças gráficas compostas com os vetores do kit. A base de embalagens gerada por IA deixou de ser usada.

## Referências estudadas

MANUAL e Hers foram observadas apenas por padrões abstratos: hierarquia direta, repetição de CTA, explicação gradual da jornada, módulos de confiança e leitura mobile. Conteúdos médicos, depoimentos, alegações, visuais e código não foram copiados.

- https://www.manual.com.br/
- https://www.forhers.com/hair-care
