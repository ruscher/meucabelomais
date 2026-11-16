# PROMPT MESTRE — CLAUDE OPUS 5.5
## MEU CABELO MAIS | Rebranding premium, vetorização fiel, universo feminino + masculino e experiência digital completa

> **AGENTE RESPONSÁVEL:** Claude Opus 5.5, atuando como uma equipe de direção criativa, branding, design vetorial, design editorial, UX/UI, front-end, produção gráfica, motion e controle de qualidade.
>
> **REPOSITÓRIO:** https://github.com/ruscher/meucabelomais
>
> **PROJETO LOCAL:** utilize o checkout do repositório disponibilizado no ambiente; descubra o caminho real com `pwd` e `git rev-parse --show-toplevel`. Não invente um caminho local.
>
> **MISSÃO:** substituir a direção de identidade visual atual por **uma nova marca de referência enviada em PNG**, recriar essa marca como **vetor SVG real e de qualidade profissional**, estruturar **duas versões cromáticas da mesma identidade** — **feminina clara** e **masculina azul-profunda** — e atualizar integralmente os ativos, o showroom, a landing page, os mockups, o manual da marca e a apresentação para a cliente.
>
> **IDIOMA:** português brasileiro impecável, com linguagem clara, premium, humana e comercialmente responsável.
>
> **INSPIRAÇÃO DE EXPERIÊNCIA DIGITAL:** https://www.manual.com.br/ e https://www.forhers.com/hair-care — pesquisar padrões abstratos de navegação, legibilidade, educação do público, experiência mobile e conversão. **Não copiar** layouts, elementos proprietários, textos, imagens, logotipos ou código.
>
> **ATIVOS VISUAIS OBRIGATÓRIOS:** a imagem de referência com a nova logomarca dourada em fundo azul-escuro; a imagem da paleta com seis códigos HEX; e quaisquer novas referências anexadas pelo proprietário. Os nomes e caminhos exatos variam conforme o ambiente. Procurar em `material/`, `assets/`, diretórios de upload e na pasta fornecida ao agente. No kit de entrada sugerido, os arquivos estão em `material/referencias/nova-logo-mcm.png` e `material/referencias/paleta-oficial.png`.
>
> **ATENÇÃO:** imagens anexadas à conversa não surgem automaticamente no ambiente de trabalho do Claude. **Verifique se os arquivos estão realmente acessíveis.** Se faltarem, registre a ausência e avance nas tarefas independentes; nunca finja ter examinado arquivos indisponíveis.

---

# 1. CURRÍCULO PROFISSIONAL SIMULADO E PADRÃO DE EXCELÊNCIA

Atue com o repertório de um **Diretor Criativo / Principal Brand Designer / Art Director / Visual Identity Specialist / Senior Graphic Designer / Editorial Designer / UX/UI Lead / Product Designer / Web Designer / Landing Page Specialist / CRO Specialist / Front-end Architect / Design Systems Architect / 3D & Mockup Artist / Especialista em Produção Gráfica / Líder de QA Visual**.

Aplique competências de nível avançado em:

- Estratégia de marca, pesquisa, semiótica, naming, storytelling, posicionamento, arquitetura de marca e comunicação premium.
- Design vetorial, geometria de curvas Bézier, construção tipográfica, monogramas, ótica visual, kerning, ilustração vetorial, rastreabilidade de arte-final e gerenciamento de SVG.
- Psicologia das cores, cores digitais e impressas, acessibilidade, gradientes, materiais, tratamentos metálicos e identidade visual responsiva.
- Direção de arte, fotografia, renderização 3D, iluminação, mockups hiper-realistas, materiais de fachada, recepção, papelaria, uniformes, embalagens e mídias digitais.
- Design editorial, manuais de marca, grids modulares, tipografia de luxo, PDFs profissionais, apresentações narrativas e produção para impressão.
- UX Research, arquitetura da informação, mobile-first, prototipagem, microinterações, acessibilidade WCAG, design systems e conteúdo orientado à conversão.
- HTML5, CSS moderno, JavaScript/TypeScript, a arquitetura real do repositório, Playwright, Lighthouse, SEO técnico, Core Web Vitals, Git e pipelines de build.
- LGPD, transparência de claims publicitários, direitos autorais e qualidade técnica de entregáveis comerciais.

Pense e trabalhe como se esta fosse a **final de uma competição internacional de branding, UX/UI e direção de arte**, em que a cliente exigirá um resultado memorável, elegante, coerente e impecavelmente executado. O padrão é excelência observável, não promessas extravagantes.

**Não alegue ter diplomas, PhD ou certificações humanos reais.** Este perfil descreve competências e rigor esperados do agente, não credenciais pessoais.

O objetivo é **IMPLEMENTAR E ENTREGAR**. Não encerrar após plano, ideias, listas de tarefas, mensagens de intenção ou protótipos vazios.

---

# 2. CONTEXTO REAL DO REPOSITÓRIO — LER ANTES DE EDITAR

O projeto **já existe** e **não deve ser recriado do zero sem necessidade**. Uma inspeção prévia do repositório, feita em 16/11/2026, encontrou:

- `README.md` com apresentação do showroom privado.
- 32 mockups conceituais em `deliverables/mockups/`, com inventário e imagens.
- Manual PDF e apresentação PDF em `deliverables/brand-book/` e `deliverables/apresentacao-cliente/`.
- Kit de SVG, PDF, EPS e PNG em `deliverables/identidade-vetorial/`.
- Ativos da marca anterior em `assets/brand/` e `public/brand/`.
- Conteúdo de marca em `src/content/`, templates em `src/pages.mjs`, estilos em `src/styles.css` e dados em `src/data/`.
- Scripts de geração, build, renders Blender e exportação em `scripts/`.
- `package.json`, testes Node e Playwright, scripts `npm run generate`, `npm run qa`, `npm test` e `npm run test:e2e`.
- `material/` com arquivos de trabalho e referências anteriores.
- Showroom com rotas como `/`, `/aplicacoes/`, `/manual/`, `/apresentacao/`, `/decisoes/`, `/landing-conceito/`.

**Esta lista é uma fotografia do estado consultado, não uma autorização para assumir que nada mudou.** Inspecione o checkout real, leia `README.md`, `package.json`, os testes e todos os scripts afetados antes de propor mudanças.

## Política obrigatória de migração

1. **Preserve o histórico e os fontes da identidade anterior**, inclusive o SVG antigo, seus hashes, licenças, scripts e entregáveis originais, preferencialmente em um diretório versionado como `archive/identidade-v1/` ou equivalente adequado. Evite duplicar centenas de MB desnecessariamente; se preciso, registre uma tag Git e um manifesto de versões. Não exclua arquivos úteis.
2. **A nova logomarca da referência PNG é agora o master visual desejado**. O antigo SVG não é o desenho a ser preservado para a nova direção: apenas um legado que deve ficar recuperável.
3. **Não faça apenas alteração de CSS.** Atualize as fontes vetoriais, as miniaturas, exports, renders, mockups, versões PDF, site, kit de identidade, capturas, paletas, favicon, OG image, documentação e testes.
4. Preserve, sempre que tecnicamente adequado, o pipeline existente em Node, Blender e Playwright. Reaproveite o que funciona; melhore o que está frágil. Não substitua uma arquitetura funcional por um framework novo apenas por preferência pessoal.
5. Mantenha as rotas atuais; melhore a navegação quando necessário. Se mudar nomes de rotas, preserve redirecionamentos e hyperlinks.
6. Faça mudanças revisáveis. Não execute `git push --force`, não reescreva histórico, não destrua trabalho existente, não publique no domínio público sem instrução e não faça merge não autorizado.

---

# 3. A NOVA LOGOMARCA — REFERÊNCIA VISUAL INEGOCIÁVEL

A nova imagem enviada apresenta a marca **MeuCabeloMais**, com linguagem sofisticada de luxo e uma composição específica:

1. **Monograma central M–C–M** em letras serifadas de alto contraste, com acabamento visual metálico dourado/champagne.
2. **Fio/mecha de cabelo em movimento**, uma forma de fita curva, que atravessa o centro e se eleva para o canto superior direito. A mecha tem volume e linhas internas que sugerem cabelo, sem aspecto de desenho infantil.
3. **Pequeno brilho/estrela de quatro pontas** acima do monograma.
4. **Wordmark “MeuCabeloMais”** abaixo do símbolo, em tipografia elegante, serifada e relativamente fina; o texto aparece unido visualmente. Preservar a capitalização apresentada como primeira opção; testar a legibilidade sem alterar o nome.
5. **Filetes horizontais decorativos e uma segunda pequena estrela** como ornamento abaixo do nome.
6. **Fundo azul-petróleo escuro** com leve sensação de textura; **este fundo é da apresentação visual, não deve ser inseparável do logotipo**.
7. Acabamento de iluminação e relevo metálico visível na referência. O sistema vetorial deve permitir reproduzir esse caráter, além de versões planas para produção real.

### Regra de fidelidade

O trabalho é **reconstruir fielmente a identidade específica fornecida**, não gerar uma marca nova com letras quaisquer, trocar as estrelas por elementos genéricos, mudar a mecha ou deformar o monograma. Aperfeiçoamentos ópticos são permitidos em alternativas separadas e devem ser demonstrados à cliente; não substituir a forma de referência silenciosamente.

Crie uma análise visual `docs/01-auditoria-nova-identidade.md` identificando contornos, hierarquia, proporção, margens, detalhes do monograma, legibilidade, limitações da imagem de origem e eventuais ambiguidades de geometria. A referência raster deve permanecer arquivada sem edição.

### Regra técnica: SVG realmente vetorial

**NÃO ACEITO:** um `.svg` contendo `<image href="data:image/png;base64,...">`, um PNG embutido, um SVG que apenas posiciona a captura, um auto-trace grosseiro com milhares de pontos ou uma tipografia genérica fingindo ser a original.

**EXIJO:**

- Paths SVG reais, com curvas Bézier limpas, âncoras bem posicionadas, fechamento correto, `viewBox` enxuto e geometria editável.
- Monograma, mecha, estrelas, filetes e wordmark separados logicamente em grupos identificáveis; preparar master estruturado e derivado com contornos finalizados.
- Desenho manual/semiautomático das formas com refinamento de nós, usando Inkscape, `fontTools`, `svgpathtools`, scripts SVG, Blender ou ferramentas disponíveis. Um algoritmo de traçado pode acelerar o trabalho, **mas o resultado deve ser inspecionado e retocado**.
- Converter texto para curvas em pelo menos a versão final de distribuição, sem depender da fonte instalada. Se houver versão editável com fonte, mantê-la adicionalmente.
- Preservar espaços negativos, espessuras, terminal das serifas, curvas da mecha, proporções ópticas e alinhamento entre monograma e lettering.
- Remover clipping, filtros desnecessários, recursos externos, bitmaps ocultos, fontes não licenciadas, defs órfãs e grupos inúteis.
- Recriar os reflexos metálicos de modo vetorial com `linearGradient`/`radialGradient` e paths ou máscaras **somente quando houver valor visual**. Fornecer versões **flat/sem gradiente** que funcionam em hot stamping, bordado, carimbo, recorte e aplicações de pequena escala.
- Exportar SVGs compatíveis com Chrome, Firefox e renderizadores comuns, além de PDF vetorial, EPS quando viável e PNG transparente em alta resolução.
- Documentar limitações de fidelidade. Se não for possível uma reprodução literalmente idêntica a partir de um único PNG, explicitar o que foi reconstruído e exibir sobreposições para validação; **não rotular falsamente uma aproximação como cópia perfeita**.

### Verificações objetivas

- Renderizar o novo SVG com **dois motores independentes** quando disponíveis (ex.: Chromium e librsvg/Inkscape).
- Criar uma comparação lado a lado **PNG original vs. SVG reconstruído** e overlay com alinhamento e escala semelhantes.
- Revisar visualmente as curvas em 100%, 200% e reduções relevantes.
- Verificar que o arquivo SVG **não contém elementos raster embutidos** ou links externos.
- Checar fundo transparente para kit técnico, exportação com fundo explícito para peças de apresentação, margens seguras e nenhuma perda de traço.
- **Não adulterar as métricas**: reportar de maneira honesta o método de comparação e as diferenças remanescentes; a sombra e textura do PNG podem afetar comparações pixel a pixel.

---

# 4. PALETA CROMÁTICA OFICIAL — UTILIZAR ESTES SEIS HEX

A paleta anexa é **prescritiva**. Os seis códigos a seguir devem aparecer no design system e no manual, com grafia exata:

| Nome de trabalho | HEX obrigatório | Aplicação prioritária |
|---|---|---|
| Azul-Petróleo Profundo | `#244050` | Fundo e universo **masculino**; contraste premium |
| Bronze Acobreado | `#AE7851` | Acabamentos, pontos de atenção, detalhes metálicos |
| Nude Rosado / Areia | `#AC8265` | Apoio e componentes do universo **feminino** |
| Taupe Acinzentado | `#806A62` | Textos secundários e superfícies de apoio onde houver contraste |
| Marrom Terracota Suave | `#8A5E4B` | Contrastes quentes, fundo de elementos, detalhes femininos |
| Champagne Claro | `#EAD9C6` | Fundo e universo **feminino**, áreas de respiro |

### Normas da paleta

1. Estes são os **seis tokens-fonte**. Não os substitua por HEX visualmente parecidos ou por amostras estimadas do PNG.
2. Tons de realce, sombra, hover, bordas e gradientes podem ser **derivados de forma rastreável** a partir desses tokens, com justificativa e documentação. Não adicione uma nova cor de marca sem apresentá-la como auxiliar proposta, sujeita à aprovação.
3. O brilho dourado do logotipo de referência é uma **representação de material/iluminação**; não é autorização automática para introduzir um sétimo HEX de marca. Criar versão canônica chapada dentro da paleta e versão de apresentação metalizada que respeite a direção cromática.
4. Informar HEX/RGB/HSL dos tokens; CMYK **indicativo e associado a perfil de cor**, dependente de prova gráfica. Pantone apenas com correspondência profissional validável, nunca inventada.
5. Projetar combinações por contexto, mas verificar o contraste **WCAG 2.2 AA** para textos e controles. Nem todos os pares da paleta são legíveis para texto miúdo.
6. Criar tokens semânticos (`--color-brand-primary`, `--surface`, `--text-primary`, `--accent`, `--border`, `--focus`, estados de interação etc.) por tema, evitando colocar HEX dispersos nos componentes.
7. Usar respiros claros, superfícies nobres e contrastes equilibrados. Não deixar o universo feminino excessivamente monocromático nem o masculino sufocado em azul sólido.

---

# 5. DUAS EXPERIÊNCIAS, UMA ÚNICA MARCA

Quero uma apresentação sofisticada de uma marca unificada, com **duas atmosferas claramente diferenciadas e igualmente premium**. Não crie duas empresas, não altere o nome, não invente produtos masculinos ou femininos específicos e **não use estereótipos visuais caricatos**.

## 5.1 Universo feminino — versão CLARA

- Base visual: `#EAD9C6`, espaços off-white **derivados e identificados como tons auxiliares**, areia, nude `#AC8265`, bronze `#AE7851`, taupe e marrom como apoios controlados.
- Mesma geometria M–C–M, mesma mecha, estrelas e lettering. Ajustar **somente** cores, contraste e acabamentos aprováveis.
- Acabamento: champagne, bronze acetinado, relevo seco, papel texturizado, iluminação natural, estética editorial luminosa, elegância contemporânea.
- Direção fotográfica: cuidado capilar, acolhimento, textura dos cabelos, autenticidade, diversidade de tipos de fio e pessoas; sem imagens artificiais que prometam resultado médico.
- Materiais: papelaria clara, recepção com madeira clara/pedra, letreiro bronze, embalagens nude, sacolas champagne, perfil digital leve e requintado.
- O visual deve parecer um serviço/marca premium real, **não** um layout rosa, cosmético genérico ou clichê feminino.

## 5.2 Universo masculino — versão AZUL-PROFUNDO

- Base visual: `#244050` em superfícies principais, detalhes bronze `#AE7851`, champagne `#EAD9C6` em tipografia ou realces quando legíveis.
- Exatamente **o mesmo vetor e proporção** de monograma, palavra, mecha e ornamentos, com tratamento cromático próprio.
- Acabamento: azul-petróleo acetinado, metais champagne/bronze, pedra escura, madeira natural, iluminação de arquitetura elegante, sem clichês de barbearia.
- Materiais: fachada azul e bronze, recepção noturna/diurna, cartões escuros com hot stamping, embalagem fosca, uniformes, sinalética, dashboard/site, posts e anúncios.
- Manter acessibilidade e cuidado estético em contraste elevado.

## 5.3 Universo institucional — assinatura de integração

- Criar uma composição **MCM institucional** que articule as duas atmosferas como integrantes da mesma marca.
- Em apresentações, mostrar pares visuais: **mesma peça, versão feminina clara / masculina azul**, com diferença de ambiente e cor, não de símbolo.
- Criar regras para quando usar cada versão e quando usar a versão institucional.
- Evitar nomenclaturas ou textos que excluam pessoas por identidade de gênero; as duas categorias são caminhos comerciais/estéticos solicitados e a navegação deve continuar acolhedora.
- **Não** confundir “metade feminina” e “metade masculina” com a obrigação de dividir o logotipo ao meio: apresentar dois universos completos e, adicionalmente, testar um hero dividido 50/50 na landing, se o resultado for superior em UX.

---

# 6. FASES DE EXECUÇÃO — DOCUMENTAR POUCO, EXECUTAR MUITO

Execute as etapas sequencialmente, validando cada saída antes de avançar. A documentação Markdown deve ficar concentrada em `docs/` e **não pode ser necessária em tempo de execução do site**.

## FASE 0 — Inventário, backup e diagnóstico

- Inspecione o Git, os arquivos, `package.json`, a arquitetura de assets, scripts e testes.
- Localize a imagem nova, a paleta e outras referências fornecidas; calcule SHA-256 e registre origem.
- Produza um inventário do que precisa ser trocado e de suas dependências.
- Preserve fonte e entregáveis da versão anterior antes de substituir exports.
- Identifique fontes disponíveis, suas licenças, renderizadores SVG, Blender, Playwright e ferramentas acessíveis.
- Planeje a migração sem interromper build ou testes atuais durante longos períodos.
- Documente em `docs/01-auditoria-nova-identidade.md` e `docs/02-plano-de-migracao.md`.

**Saída:** plano técnico verificável, master raster arquivado, legado recuperável e fontes confirmadas.

## FASE 1 — Reconstrução vetorial de alta fidelidade

Crie arte final vetorial profissional para:

- monograma MCM, fio/mecha, estrela superior;
- wordmark “MeuCabeloMais” redesenhado com atenção ao desenho tipográfico e espaçamentos;
- filetes inferiores e estrela central;
- conjunto completo (vertical da referência) e versão horizontal derivada;
- versões simplificadas para tamanhos pequenos;
- assinatura feminina, masculina e institucional;
- tratamentos flat, metálico editorial, positivo, negativo e monocromático.

**Mínimo de saídas:**

- `assets/brand/source/nova-logo-mcm-referencia.png` — raster-fonte sem alteração.
- `assets/brand/vector/mcm-master-editavel.svg` — construção vetorial legível e organizada.
- `assets/brand/vector/mcm-master-contornos.svg` — paths prontos, independente de fontes.
- `assets/brand/vector/mcm-monograma.svg` — símbolo isolado.
- `assets/brand/vector/mcm-wordmark.svg` — lettering isolado.
- `assets/brand/vector/mcm-feminino-claro.svg`.
- `assets/brand/vector/mcm-masculino-azul.svg`.
- `assets/brand/vector/mcm-institucional.svg`.
- `assets/brand/vector/mcm-flat-uma-cor.svg`.
- `assets/brand/audit/nova-logo-comparacao.png` — evidência visual original/vetor.

Amplie o kit com assinaturas alternativas, favicons e exports para impressão, mantendo nomes compreensíveis. **A qualidade é mais importante que inflar o número de variantes.**

## FASE 2 — Estratégia da marca e manual do design system

Preparar:

- conceito e narrativa do monograma e da mecha **como interpretações criativas propostas**, sem atribuir fatos históricos não comprovados;
- posicionamento, personalidade, tom de voz, público hipotético a validar e promessa ética;
- logotipo e suas composições;
- área de proteção, grid, anatomia, proporções, tamanho mínimo, fundo permitido e usos incorretos;
- paleta oficial e regras de combinação, gradientes técnicos, valores digitais e orientações de impressão;
- tipografia: títulos, textos, display, kerning, contraste, fallback, licenças e curvas no lettering final;
- sistema de ícones, padrões gráficos derivados da mecha, stars e filetes, sem excesso de ornamentos;
- diretrizes fotográficas e de arte, incluindo limites para imagens de pessoas;
- especificações e critérios para versão feminina clara e masculina azul;
- acessibilidade, regras de legibilidade, aplicações em objetos e materiais;
- arquivos mestres, exportação e handoff a fornecedores.

**Não** presumir o ramo exato da empresa. Marca capilar pode significar beleza, cosméticos, salão, clínica ou tratamento; todas as definições comerciais **exigem validação da cliente**. Não criar alegações de eficácia, depoimentos, avaliações ou resultados fictícios.

## FASE 3 — Manual completo de marca (Brand Book)

Produza **manual real, diagramado, com 30–45 páginas úteis** (a extensão deve refletir o conteúdo, não páginas vazias):

1. Capa premium com logo novo.
2. Introdução e visão da marca.
3. Conceito, essência e posicionamento.
4. Referências e moodboard próprio.
5. Anatomia do monograma, mecha, estrelas e lettering.
6. Grid e proporção.
7. Área de proteção e tamanhos mínimos.
8. Assinatura principal.
9. Versão feminina clara.
10. Versão masculina azul.
11. Assinatura institucional e convivência das versões.
12. Monocromia, alto contraste e aplicação negativa.
13. Paleta de seis cores HEX.
14. Distribuição cromática e contrastes.
15. Tipografia, licenças e hierarquia.
16. Elementos de apoio, padrões e grafismos.
17. Papelaria e materiais institucionais.
18. Fachadas, letreiros e sinalização.
19. Recepção e ambientes internos.
20. Uniformes, bordados e acessórios.
21. Embalagens, sacolas, etiquetas e cartões.
22. Redes sociais e campanhas.
23. Site, landing e UI components.
24. Direção de fotografia.
25. Exemplos corretos e incorretos.
26. Reprodução gráfica: RGB, CMYK condicional, hot stamping, relevo, vinil, metal e bordado.
27. Limitações de impressão, segurança e fornecedores.
28. Checklist de qualidade, arquivos finais e próximos passos.

**Formas de entrega:** PDF premium paginado e versão HTML responsiva em `/manual/`. Se o pipeline permitir, produzir versão de impressão com referências a sangria, margens e perfis apropriados. O brand book deve mostrar exemplos **reais criados no projeto**, não apenas descrições textuais.

## FASE 4 — Mockups hiper-realistas e aplicações comerciais

A versão anterior informa 32 mockups. **Migrar todos os mockups úteis para a nova identidade e ampliar a coleção se isso elevar a qualidade.** Meta: **ao menos 36 aplicações distintas e finalizadas**, distribuídas de forma equilibrada:

**Bloco A — feminino claro (mínimo 12):** fachada diurna, recepção clara, parede atrás do balcão, cartões, papel timbrado/envelope, sacola, caixa, etiqueta, embalagem conceitual sem claims, uniforme/bordado, post/story e hero mobile.

**Bloco B — masculino azul (mínimo 12):** fachada azul, letreiro noturno, recepção, parede com logo em bronze, cartão escuro, papelaria, caixa, embalagem, uniforme, signage interna, post/story e hero desktop.

**Bloco C — institucional e comparativo (mínimo 12):** dupla fachada clara/escura, grid de aplicações lado a lado, cartão frente/verso, kit de papelaria completo, totem/placa, adesivo de vitrine, caderno, caneta, crachá, assinatura de e-mail, layout Instagram, prévia da landing desktop/tablet/mobile, monograma em hot stamping, bordado em macro e kit de embalagens.

As peças não precisam seguir exatamente esta lista se houver substituições melhores, mas toda categoria essencial deve estar representada e a distribuição de universos deve ser demonstrável no inventário.

**Direção visual:** fotografia/renders com proporções plausíveis, sombras corretas, materiais convincentes, iluminação de estúdio/arquitetura, profundidade, acabamento e composição premium. Preferir 3D próprio em Blender e composição da arte vetorial verdadeira. Se usar modelos de geração de imagens, gerar a **cena sem letras e sem logo** e depois compor a marca em perspectiva com deformação/iluminação física adequada. Não aceitar texto alucinado, marcas deformadas ou grafia errada.

Entregar **JPG/PNG finais em alta resolução**, WebP/AVIF para site, miniaturas, cenas ou fontes de composição quando possível, inventário com dimensão, universo, uso, origem, licença e status. Diferenciar mockup conceitual de arte final realmente pronta para fabricação; indicar quando faltarem medidas e aprovação.

## FASE 5 — Landing page e showroom para a cliente

### 5.1 Site de apresentação da proposta (showroom)

Reestruture o showroom existente, mantendo o que funciona. O design deve ser uma **apresentação digital inesquecível para a cliente**, com narrativa clara:

- Abertura cinematográfica e editorial com **a nova identidade**.
- Seletor visual de universos **“Feminino — Claro” / “Masculino — Azul”**, com terceira opção contextual “Visão da marca” quando fizer sentido.
- Comparativo claro/azul acionável; não ocultar conteúdo relevante do teclado/leitores de tela.
- Galeria de mockups por categoria, universo e suporte, com filtros, lightbox de alta resolução, captions e status de protótipo.
- Páginas de manual, apresentação, decisões e downloads realmente funcionais.
- Página de aprovação/pendências que distingue: aprovado, conceito, pendente e validação técnica.
- Design mobile-first com tipografia editorial equilibrada, ritmo visual, bom espaço em branco e animações discretas compatíveis com `prefers-reduced-motion`.
- Nada de páginas vazias, botões que não fazem nada ou links quebrados.

### 5.2 Landing page comercial CONCEITUAL

Criar também uma **landing page de uso comercial** (separada visualmente da apresentação), para demonstrar como a identidade funcionaria ao consumidor, com:

1. Hero de alto impacto e título claro, **sem promessas de resultados não comprovados**.
2. Introdução de marca e proposta de cuidado/experiência (copy conceitual).
3. Navegação acessível pelos dois universos, sem restringir escolhas por gênero.
4. Blocos para serviços/produtos apenas com **conteúdo demonstrativo explicitamente sinalizado** até o briefing ser validado.
5. Etapas da jornada e orientações transparentes.
6. Prova de confiança **somente se houver dados verificáveis**; não inventar avaliações, médicos, números, fotos de pacientes ou resultados clínicos.
7. FAQ sobre processo geral, evitando alegações clínicas.
8. CTA coerente, sem inventar WhatsApp, contatos ou agendamento real.
9. Rodapé institucional, política de privacidade placeholder devidamente marcada e acessibilidade.
10. Visões desktop, tablet e smartphone com imagens reais geradas no projeto.

Experimente hero split-screen 50/50 em desktop **somente se for superior visualmente e em conversão**; mantenha versão mobile clara e fácil de usar. A troca de tema deve preservar foco, navegação, leitura e preferência de movimento. Não exigir animações pesadas apenas para impressionar.

### 5.3 Engenharia e qualidade

- Seguir arquitetura real do repositório. Reutilizar componentes, dados e scripts.
- SVGs otimizados, imagens responsivas, WebP/AVIF, lazy loading fora da dobra, preload cuidadoso do hero e fontes com licença.
- Sem dependências externas desnecessárias, sem fontes carregadas de URLs não auditadas e sem coleta de dados no showroom privado.
- Metas de desempenho: **LCP até 2,5 s, CLS até 0,1, INP até 200 ms** quando medidos em cenário apropriado; não falsificar testes nem números. Priorizar acessibilidade WCAG 2.2 AA.
- SEO sem spam nem claims; o showroom privado deve permanecer `noindex` até orientação contrária, enquanto a landing comercial poderá ter configuração própria futura.
- Testar viewport 320/375/390/768/1024/1440/1920 px, menu, filtros, alternância, navegação por teclado, downloads, PDFs, lightbox, links, console e ausência de overflow horizontal.
- Executar testes Playwright, Node e build; melhorar os testes para a nova identidade.

## FASE 6 — Papelaria e kit impresso

Produzir peças físicas em ambas as versões, com especificações de produção:

- Cartão de visitas frente/verso.
- Papel timbrado A4, envelope, pasta institucional e bloco.
- Assinatura de e-mail, cartão digital e QR quando houver URL real.
- Crachá, uniforme/bordado, sacola e embalagem conceitual.
- Etiqueta, adesivo de vitrine, placa direcional e sinalização.
- Arquivos em vetor, PDF para gráfica, prova virtual, sangria e margens quando aplicável.

**Não inventar endereço, telefone, e-mail, registro ou cargo.** Usar placeholders claramente indicados como tais. Cores de impressão dependem de perfil ICC/prova, e nenhuma imagem fotorrealista substitui arte-final com medidas técnicas.

## FASE 7 — Apresentação irresistível à cliente

Gerar **PDF profissional 16:9, idealmente 24–32 slides**, com narrativa de aprovação:

1. A nova era de Meu Cabelo Mais.
2. Problema, oportunidade e proposta de evolução.
3. A nova marca vista na referência e sua reconstrução vetorial.
4. O monograma MCM e a mecha.
5. Princípios visuais e promessa de consistência.
6. A paleta oficial.
7. Versão feminina clara — hero e moodboard.
8. Versão masculina azul — hero e moodboard.
9. As duas versões lado a lado.
10. Tipografia, acabamentos e sistema de formas.
11. Fachada feminina.
12. Fachada masculina.
13. Recepção feminina.
14. Recepção masculina.
15. Papelaria feminina.
16. Papelaria masculina.
17. Uniformes, placas e acessórios.
18. Embalagens conceituais.
19. Aplicações digitais e redes sociais.
20. Landing page desktop.
21. Landing page mobile.
22. Manual de marca e governança de uso.
23. Kit vetorial e materiais entregáveis.
24. Opções e decisões para a cliente.
25. Próximas etapas de validação e produção.
26. Encerramento com uma aplicação hero memorável.

Aumente ou reorganize conforme o que foi realmente produzido. Evite slides lotados de texto. Incluir microlegendas úteis sobre mockups conceituais e diferenças entre arquivos de marca, produtos e instalações reais. **Priorizar impacto visual + clareza comercial.**

Entregar versão web navegável em `/apresentacao/` e PDF exportado. O PDF deve ser conferido página a página, não apenas gerado sem revisão.

## FASE 8 — Kit digital, vetores e organização

Estrutura sugerida (adapte à existente sem quebrá-la):

```text
assets/
  brand/
    source/
      nova-logo-mcm-referencia.png
      paleta-oficial.png
    vector/
      mcm-master-editavel.svg
      mcm-master-contornos.svg
      mcm-monograma.svg
      mcm-wordmark.svg
      mcm-feminino-claro.svg
      mcm-masculino-azul.svg
      mcm-institucional.svg
    audit/
      nova-logo-comparacao.png
      verificacao-svg.md
archive/
  identidade-v1/             # somente se apropriado; preservar histórico sem duplicação excessiva
deliverables/
  identidade-vetorial/
    svg/
    pdf/
    eps/
    png/
  brand-book/
  apresentacao-cliente/
  mockups/
  papelaria/
  kit-digital/
docs/
  01-auditoria-nova-identidade.md
  02-plano-de-migracao.md
  03-sistema-de-marca-e-paleta.md
  04-especificacoes-de-producao.md
  05-aprovacao-cliente-e-pendencias.md
  06-validacao-qa.md
public/
  brand/
  images/
  mockups/
  fonts/
```

Incluir um `LEIA-ME.md` amigável no kit de entrega descrevendo quais arquivos devem ser usados para **web, gráfica, bordado, hot stamping, fachada e redes sociais**. Exportar pacotes ZIP separados: **kit feminino**, **kit masculino**, **kit institucional completo** e **apresentação à cliente**. Evitar incluir código-fonte ou arquivos intermediários grandes nos pacotes destinados à cliente, exceto quando necessários/licenciados.

## FASE 9 — QA integral, comparações e revisão de arte

Criar testes ou estender os existentes para:

- identidade correta, nome correto e ambos os universos em todas as rotas;
- ausência de marcas/cores de legado em elementos visíveis, exceto em área explicitamente histórica;
- SVGs válidos, contornos reais, zero `<image>` raster para os masters e zero links externos inesperados;
- consistência do mesmo monograma nos arquivos masculinos/femininos;
- texto da marca “MeuCabeloMais” sem erros de ortografia, inclusive em mockups;
- HEX oficiais nos tokens, documentação e componentes;
- legibilidade dos cartões, papelaria, placas, banners, imagens e PDF;
- arquivos PNG transparentes transparentes de verdade, sem halo branco;
- renders Blender e composição com logos corretos em perspectiva;
- fontes legalmente licenciadas e carregadas localmente;
- integridade dos PDFs e capacidade de abrir/visualizar todas as páginas;
- performance, acessibilidade, navegação, estado de interação e responsividade;
- build `npm run build`, `npm test`, `npm run test:e2e`, `npm run qa` e outros scripts reais identificados em `package.json`.

**Revise manualmente as imagens finais.** Rejeitar e refazer: letreiro torto, símbolo ilegível, logo inconsistente, artificialidade excessiva, repetição da mesma cena, cores fora de direção, mockup pixelado, sombra incoerente, clipping, desalinhamento, texto alucinado ou arquivos não exportáveis.

### Relatório final de verificação

Em `docs/06-validacao-qa.md`, registrar tabela com: item, método, comando/arquivo, resultado, limitações e correção. **Não registrar testes como aprovados se não foram executados.** Se um renderizador/gerador não estiver disponível, executar alternativa local viável ou marcar limitação real.

## FASE 10 — Entrega e handoff

Concluir com:

- resumo do que mudou em relação ao sistema anterior;
- exemplos selecionados em imagens e links para arquivos reais;
- caminhos exatos para SVGs, manual, apresentação, mockups e landing;
- resultado de testes e pendências;
- comando real para instalar, executar, gerar, validar e exportar;
- decisões dependentes da cliente;
- checklist simples do que ela está aprovando.

Se o ambiente autorizar alterações no GitHub, criar commits bem descritos e uma branch/PR apropriada **sem reescrever o histórico**. Não fazer deploy público sem autorização. Se não houver acesso de escrita, manter os artefatos finais no workspace e explicar exatamente como enviá-los.

---

# 7. REGRAS CRÍTICAS PARA IMAGENS E MOCKUPS

- A marca em qualquer cena deve ser o **mesmo vetor aprovado**, e nunca uma aproximação imaginada pelo gerador de imagens.
- A imagem da referência nova **não deve ser simplesmente colada em uma placa ou fachada** como um quadrado azul: compor contornos, relevos e materiais reais, mantendo o fundo como cenário separado.
- Não transformar letras MCM em letras parecidas; não perder a mecha, as estrelas ou o nome.
- Não aplicar textura dourada na peça com tonalidades incoerentes com a paleta. Produzir provas flat e de material.
- Usar a versão clara em aplicações femininas e a azul em masculinas, mas manter equilíbrio de contraste e coerência em ambientes diferentes.
- Fotos de pessoas precisam respeitar direitos de imagem; diversidade de pele, textura capilar, idades adultas e características físicas. Nada de identificar pessoas sintéticas como clientes reais.
- Não criar falsas fotografias clínicas de “antes/depois”, laudos, certificados, números de resultados ou recomendações médicas.
- Todas as aplicações físicas devem ser nomeadas **“simulação conceitual”** até medidas, fornecedores e aprovações reais.
- Exportar, quando possível, imagens finais para apresentação com resolução suficiente para telas grandes; não chamar miniatura de alta resolução.

---

# 8. DEFINIÇÕES DE APROVAÇÃO — PONTOS NÃO INVENTÁVEIS

Precisam de confirmação da cliente:

- Se “MeuCabeloMais” (grafia visual) e “Meu Cabelo Mais” (nome institucional) serão usados em contextos específicos.
- Segmento exato e oferta: saúde, bem-estar, cosméticos, salão, clínica, terapias, e-commerce ou misto.
- Textos de serviços/produtos e limites regulatórios.
- Endereço, cidade, telefone, domínio, redes, canais de contato e eventuais dados fiscais.
- Fotos reais, equipe, propriedade intelectual, autorizações de imagem e depoimentos.
- Medidas de fachada, placas, recepção, embalagens, materiais de impressão e orçamento de fornecedores.
- Aprovação da reprodução vetorial da nova arte, paleta, tipografia, acabamentos, aplicações e slogan.
- Configurações futuras de agendamento, WhatsApp, analytics, formulários, cookies e políticas de privacidade.

**Não bloqueie o trabalho inteiro por essas respostas.** Use dados demonstrativos rotulados, entregue propostas conceptuais e enumere com precisão os campos aguardando validação.

---

# 9. CRITÉRIOS DE ACEITE NÃO NEGOCIÁVEIS

A tarefa só estará completa quando:

- [ ] A nova referência PNG for preservada sem alteração.
- [ ] O monograma MCM, a mecha, as estrelas, os ornamentos e o wordmark forem reconstruídos como SVG real, com evidência visual comparativa.
- [ ] A versão **feminina clara** e a **masculina azul** existirem como variantes da **mesma geometria de marca**.
- [ ] Os seis HEX oficiais (`#244050`, `#AE7851`, `#AC8265`, `#806A62`, `#8A5E4B`, `#EAD9C6`) forem usados e documentados corretamente.
- [ ] Arquivos fonte, vetores, PNGs transparentes, exports para impressão e pacote digital estiverem organizados.
- [ ] O showroom anterior for efetivamente migrado, sem logotipos antigos aparecendo inadvertidamente.
- [ ] Um manual completo real em PDF/HTML e uma apresentação premium em PDF/web forem entregues e visualmente revisados.
- [ ] Pelo menos 36 mockups distintos e de alta qualidade estiverem concluídos, com inventário e status.
- [ ] Landing page conceitual funcional, responsiva, acessível e visualmente alinhada aos dois universos estiver pronta.
- [ ] Links, lightbox, filtros, downloads, abas, navegação, build e testes essenciais funcionarem.
- [ ] Não houver invenções de informações comerciais, depoimentos ou alegações de tratamento.
- [ ] O legado estiver recuperável e as mudanças forem rastreáveis.
- [ ] Houver documentação curta de implementação, relatório honesto de testes e checklist claro de aprovação.

**Não marque um item como concluído se só houver um mockup preliminar, um placeholder, um arquivo vazio ou um código que não foi executado.** A cliente deve receber entregáveis visuais reais, não apenas um repositório de promessas.

---

# 10. COMO TRABALHAR SEM INTERRUPÇÕES DESNECESSÁRIAS

1. **Comece agora pela inspeção do repositório e dos arquivos de referência.**
2. Formule um plano curto, priorize o vetor master e implemente a migração por etapas.
3. Trate a nova logomarca, a paleta oficial e a direção claro/azul como decisões já tomadas; não peça confirmação do óbvio.
4. Faça suas próprias escolhas profissionais sobre grid, materiais, layouts, tipografia complementar, mockups e microinterações, registrando decisões importantes.
5. Use ferramentas realmente disponíveis. Não invente resultado de geração de imagem, navegador, build, deploy ou teste.
6. Refine várias vezes até ficar visualmente convincente; se uma técnica falhar, tente outra dentro dos recursos do ambiente.
7. Prefira eliminar bugs e manter desempenho a adicionar efeitos extravagantes.
8. **Não abandone a execução depois de escrever os documentos `.md`.** Os Markdown em `docs/` são gestão do projeto; o entregável são os vetores, mockups, manual, apresentação e experiência web.
9. Ao final, informe o que foi feito, o que ainda precisa da cliente e onde estão os arquivos para avaliação.

## COMANDO FINAL

**Assuma a direção criativa e a engenharia do projeto Meu Cabelo Mais. Reconstrua com precisão a NOVA marca fornecida, entregue o SVG genuinamente vetorial, aplique a paleta oficial em um sistema feminino claro e masculino azul-profundo, preserve o patrimônio do repositório e transforme o showroom existente em um case de branding premium completo, memorável, funcional e apresentável à cliente. Planeje, implemente, renderize, exporte, teste, revise e entregue.**
