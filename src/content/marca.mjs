// Conteúdo de marca compartilhado por site, manual e apresentação.
// Tudo o que é proposta está marcado como proposta; nada aqui descreve operação, serviço ou resultado.

export const PROJETO = {
  nome: "Meu Cabelo Mais",
  versao: "2.0",
  data: "outubro de 2026",
  razao: "Meu Cabelo Mais Ltda.",
  cnpj: "69.781.073/0001-64",
  dominioDeclarado: "meucabelomais.com.br",
  masterSha: "329ddae76900ba22e8f888f5e8cb507822444db386c5ea5b748316e08a1911fb"
};

/** Situações possíveis — usadas como selos em toda a experiência. */
export const STATUS = {
  conceito: { rotulo: "Conceito", descricao: "Proposta criativa para avaliação." },
  pendente: { rotulo: "Pendente de aprovação", descricao: "Depende de decisão ou dado da cliente." },
  validado: { rotulo: "Validado", descricao: "Verificado tecnicamente neste projeto." }
};

export const ESSENCIA = {
  frase: "“Mais” não é excesso. É a possibilidade de sentir-se mais perto de si.",
  manifesto: [
    "Há beleza no que muda e no que permanece.",
    "No gesto de cuidar, no tempo de olhar e na liberdade de se reconhecer.",
    "Meu Cabelo Mais nasce para dar forma a esse espaço: elegante, humano e inteiramente seu."
  ],
  nome: [
    ["Meu", "Proximidade e autonomia. A marca fala com a pessoa, não sobre ela."],
    ["Cabelo", "O território. Concreto, cotidiano, parte da forma como alguém se vê."],
    ["Mais", "Uma abertura — mais expressão, mais presença, mais escolha. Nunca uma promessa de resultado."]
  ]
};

export const POSICIONAMENTO = {
  proposta: "Uma marca brasileira de beleza e cuidado capilar que traduz sofisticação em uma experiência humana, clara e coerente.",
  valor: "Transformar a relação com o cabelo em uma experiência de reconhecimento, comunicada com acolhimento, rigor e elegância.",
  aValidar: ["Modelo de operação (atendimento, produto, serviço ou combinação)", "Público prioritário e região de atuação", "Diferenciais comprováveis frente a concorrentes"],
  arquetipos: [["Cuidador", "Acolhe sem infantilizar; cuidado como respeito."], ["Criador", "Valoriza identidade, expressão e escolha individual."]]
};

export const PERSONALIDADE = [
  ["Elegante", "sem ostentação"],
  ["Segura", "sem promessas excessivas"],
  ["Humana", "sem infantilização"],
  ["Acolhedora", "sem clichês"],
  ["Contemporânea", "sem modismos descartáveis"]
];

export const VOZ = {
  usar: ["cuidado", "presença", "escolha", "reconhecer", "experiência", "tempo", "identidade"],
  evitar: ["milagre", "cura", "garantido", "perfeito", "100%", "antes e depois", "urgência artificial", "alegações clínicas sem validação"],
  exemplos: [
    ["Seu cabelo. Seu reconhecer.", "Transforma o seu cabelo em 7 dias!"],
    ["Cuidado com tempo e atenção.", "Resultado garantido ou seu dinheiro de volta."],
    ["Conheça a nossa proposta.", "Últimas vagas — corra!"]
  ]
};

export const TAGLINES = [
  "Seu cabelo. Seu reconhecer.",
  "Mais de você, em cada fio.",
  "A beleza de se reconhecer.",
  "Presença começa em si.",
  "Cuidado que encontra você."
];

/** Cores do master (extraídas dos gradientes do SVG) e paleta de apoio proposta. */
export const CORES_ORIGINAIS = [
  { nome: "Ardósia profunda", hex: "#30404E", papel: "“Meu” e “Mais” no wordmark" },
  { nome: "Ardósia", hex: "#485462", papel: "Meio-tom do wordmark" },
  { nome: "Azul mineral", hex: "#688494", papel: "“Cabelo” e base do monograma" },
  { nome: "Pervinca do monograma", hex: "#6F87A2", papel: "Face do monograma" },
  { nome: "Prata", hex: "#B0B0B0", papel: "Brilho metálico do relevo" },
  { nome: "Prata clara", hex: "#E9E9E8", papel: "Luz do relevo" },
  { nome: "Grafite", hex: "#262524", papel: "Sombra do relevo" }
];

export const CORES_APOIO = [
  { nome: "Carvão", hex: "#1D2027", papel: "Fundo principal escuro, texto", texto: "#EEEAE2" },
  { nome: "Pervinca", hex: "#7086A2", papel: "Acento, links em fundo escuro", texto: "#1D2027" },
  { nome: "Prata", hex: "#A5A8B2", papel: "Filetes, ícones, metal", texto: "#1D2027" },
  { nome: "Gelo", hex: "#C3D4D8", papel: "Superfícies frias, névoa", texto: "#1D2027" },
  { nome: "Pérola", hex: "#D8D4C9", papel: "Superfícies quentes, papelaria", texto: "#1D2027" },
  { nome: "Papel", hex: "#EEEAE2", papel: "Fundo principal claro", texto: "#1D2027" }
];

export const rgb = (/** @type {string} */ hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)).join(" · ");

export const TIPOGRAFIA = [
  { familia: "GFS Didot", uso: "Exclusiva do wordmark — já convertida em curvas nos arquivos de marca. Não usar em textos.", licenca: "SIL OFL 1.1" },
  { familia: "Bodoni Moda", uso: "Títulos, citações e números de destaque. Tamanho ótico ajustado automaticamente.", licenca: "SIL OFL 1.1" },
  { familia: "Lato", uso: "Texto corrido, interface, legendas e rótulos em caixa alta com espacejamento.", licenca: "SIL OFL 1.1" }
];

export const ATMOSFERAS = [
  {
    id: "editorial-silver", nome: "Editorial Silver", status: "Recomendada",
    resumo: "Pérola, papel e pedra clara com aço escovado e azul mineral. Luz natural, respiro editorial.",
    cores: ["#EEEAE2", "#D8D4C9", "#A5A8B2", "#7086A2", "#1D2027"],
    imagem: "25-letreiro-aco-escovado",
    notas: { legibilidade: 5, reproducao: 5, custo: 4, coerencia: 5 }
  },
  {
    id: "deep-signature", nome: "Deep Signature", status: "Alternativa",
    resumo: "Carvão e ardósia dominantes, contraste arquitetônico e metal em pontos de luz. Mais noturna e austera.",
    cores: ["#17191F", "#1D2027", "#30404E", "#688494", "#C3D4D8"],
    imagem: "02-letreiro-noturno",
    notas: { legibilidade: 4, reproducao: 4, custo: 3, coerencia: 4 }
  },
  {
    id: "soft-ritual", nome: "Soft Ritual", status: "Alternativa",
    resumo: "Névoa azul-gelo, neutros luminosos e materiais táteis. Mais acolhedora, menos contraste.",
    cores: ["#F7F5F0", "#C3D4D8", "#D8D4C9", "#A5A8B2", "#485462"],
    imagem: "28-kit-presente-aberto",
    notas: { legibilidade: 3, reproducao: 4, custo: 4, coerencia: 4 }
  }
];

export const CRITERIOS = {
  legibilidade: "Contraste da assinatura e do texto em uso real",
  reproducao: "Fidelidade em impressão, metal, bordado e tela",
  custo: "Viabilidade de acabamentos e materiais",
  coerencia: "Aderência às cores do master"
};

/** Itens de decisão: o que a cliente aprova, valida ou informa. */
export const DECISOES = [
  { grupo: "Aprovar", itens: [
    ["Direção visual Editorial Silver", "pendente", "Ou escolher Deep Signature / Soft Ritual como atmosfera principal."],
    ["Assinatura horizontal e wordmark isolado", "pendente", "Variantes propostas para fachadas, cabeçalhos e espaços estreitos."],
    ["Padrão gráfico do monograma", "pendente", "Usado em papel de seda, verso de cartões e fundos."],
    ["Tagline", "pendente", "Escolher uma entre as propostas ou seguir sem tagline."],
    ["Tipografia de apoio Lato", "pendente", "Substitui fontes de sistema; licença aberta (OFL)."]
  ] },
  { grupo: "Validar", itens: [
    ["Modelo de operação e oferta", "pendente", "Define linguagem, jornada e quais aplicações fazem sentido."],
    ["Público prioritário e região", "pendente", "Orienta fotografia, tom e canais."],
    ["Uso público do CNPJ e do domínio", "pendente", "Dados declarados em material/info.txt; confirmar antes de publicar."],
    ["Revisão jurídica/regulatória", "pendente", "Obrigatória se houver saúde, diagnóstico, tratamento ou produto cosmético."]
  ] },
  { grupo: "Informar", itens: [
    ["Contatos e canais oficiais", "pendente", "Telefone, e-mail, WhatsApp, redes e endereço."],
    ["Medidas físicas", "pendente", "Fachada, testeira, recepção, embalagens e uniformes."],
    ["Equipe e funções", "pendente", "Para crachás, assinaturas de e-mail e cartões."],
    ["Política de privacidade", "pendente", "Necessária antes de qualquer formulário que colete dados."]
  ] },
  { grupo: "Já verificado", itens: [
    ["Master preservado", "validado", "SHA-256 idêntico ao arquivo original em todas as etapas."],
    ["Wordmark em curvas", "validado", "Comparado pixel a pixel com o master em dois renderizadores; diferença apenas de antialiasing."],
    ["Licenças tipográficas", "validado", "GFS Didot, Bodoni Moda e Lato sob SIL Open Font License."]
  ] }
];

export const ENTREGAVEIS = [
  ["Kit de identidade", "20 SVGs em curvas, PDF e EPS para fornecedores, PNGs em alta resolução, ícone e favicons.", "/downloads/kit-identidade-meu-cabelo-mais.zip"],
  ["Manual de marca", "PDF A4 diagramado com regras, exemplos e pendências.", "/downloads/manual-meu-cabelo-mais.pdf"],
  ["Apresentação", "Deck 16:9 em PDF para reunião e projeção.", "/downloads/apresentacao-meu-cabelo-mais.pdf"],
  ["Mockups", "Simulações em alta resolução com inventário de origem e situação.", "/aplicacoes/"]
];

export const PROXIMOS_PASSOS = [
  ["Aprovar a direção", "Atmosfera, variantes, padrão e tagline."],
  ["Discovery comercial", "Operação, público, oferta e diferenciais."],
  ["Dados reais", "Contatos, equipe, endereço e textos legais."],
  ["Fornecedores e provas", "Orçamentos, amostras físicas e provas de cor."],
  ["Artes-finais", "Arquivos de produção peça a peça, com medidas aprovadas."]
];
