// Conteúdo de marca compartilhado por site, manual e apresentação — nova identidade MCM.
// Tudo o que é proposta está marcado como proposta; nada aqui descreve operação, serviço ou resultado.
import { DERIVADOS, ESQUEMAS, PALETA, contraste, hsl, rgbTexto } from "./paleta.mjs";

export const PROJETO = {
  nome: "Meu Cabelo Mais",
  grafia: "MeuCabeloMais",
  versao: "3.0",
  data: "novembro de 2026",
  razao: "Meu Cabelo Mais Ltda.",
  cnpj: "69.781.073/0001-64",
  dominioDeclarado: "meucabelomais.com.br",
  referenciaSha: "4571d56cd3b5081b4b9e6e9a61feccf597b5d12c5988eb7970483c2657b49486",
  legadoSha: "329ddae76900ba22e8f888f5e8cb507822444db386c5ea5b748316e08a1911fb"
};

/** Situações possíveis — usadas como selos em toda a experiência. */
export const STATUS = {
  aprovado: { rotulo: "Aprovado", descricao: "Aprovado pela cliente." },
  conceito: { rotulo: "Conceito", descricao: "Proposta criativa para avaliação." },
  pendente: { rotulo: "Pendente", descricao: "Depende de decisão ou dado da cliente." },
  validado: { rotulo: "Validação técnica", descricao: "Verificado tecnicamente neste projeto (não é aprovação da cliente)." }
};

export const ESSENCIA = {
  frase: "Uma única marca, dois modos de chegar até ela.",
  manifesto: [
    "Há beleza no que muda e no que permanece.",
    "O fio que atravessa as letras é o mesmo para todas as pessoas — muda a luz, muda o ambiente, a marca continua inteira.",
    "MeuCabeloMais dá forma a esse cuidado: elegante, humano e de quem o vive."
  ],
  nome: [
    ["Meu", "Proximidade e autonomia. A marca fala com a pessoa, não sobre ela."],
    ["Cabelo", "O território. Concreto, cotidiano — e o centro da assinatura, em cobre."],
    ["Mais", "Abertura: mais presença, mais escolha. Nunca uma promessa de resultado."]
  ]
};

/** Leitura do símbolo — interpretação criativa proposta, não fato histórico. */
export const SIMBOLO = [
  ["M · C · M", "As iniciais formam um monograma simétrico: dois Ms serifados de alto contraste emolduram o C central, que pertence a “Cabelo”."],
  ["A mecha", "Dois fios em movimento cruzam o C e sobem para a direita. É o gesto da marca: fluidez, cuidado e direção para cima, sem desenhar um rosto ou um corpo."],
  ["A estrela", "O brilho de quatro pontas marca o ápice. Abaixo do nome, a segunda estrela entre filetes fecha a composição como um selo."],
  ["Cobre e luz", "O C e “Cabelo” levam o tom acobreado; as letras de apoio ficam em champagne (azul) ou petróleo (claro). O metal muda de leitura, não de forma."]
];

export const POSICIONAMENTO = {
  proposta: "Uma marca brasileira de cuidado capilar que traduz sofisticação em uma experiência humana, clara e coerente, para quem quer cuidar do cabelo com tempo e atenção.",
  valor: "Transformar o cuidado com o cabelo em uma experiência de reconhecimento, comunicada com acolhimento, rigor e elegância.",
  aValidar: ["Segmento e oferta (salão, clínica, terapia, cosméticos, e-commerce ou combinação)", "Público prioritário e região de atuação", "Diferenciais comprováveis frente a concorrentes", "Limites regulatórios da comunicação"],
  promessa: "A marca promete atenção e clareza — nunca resultado.",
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
    ["Seu cabelo. Seu tempo.", "Transforma o seu cabelo em 7 dias!"],
    ["Cuidado com tempo e atenção.", "Resultado garantido ou seu dinheiro de volta."],
    ["Conheça a nossa proposta.", "Últimas vagas — corra!"]
  ]
};

export const TAGLINES = [
  "Seu cabelo. Seu tempo.",
  "Mais de você, em cada fio.",
  "A beleza de se reconhecer.",
  "Cuidado que encontra você."
];

/** Os dois universos e a assinatura institucional. Mesmo vetor, outra luz. */
export const UNIVERSOS = [
  {
    id: "claro", esquema: "feminino-claro", nome: "Feminino — Claro", curto: "Claro",
    resumo: "Marfim e champagne, petróleo nas letras, terracota e bronze nos acentos. Luz natural, papel texturizado, madeira clara e pedra.",
    materiais: ["Papel algodão marfim com relevo seco", "Hot stamping bronze acetinado", "Madeira clara e pedra travertino", "Linho e algodão cru"],
    fotografia: "Luz natural lateral, textura real dos fios, pele sem retoque excessivo, diversidade de tipos de cabelo e idades adultas.",
    evitar: "Rosa genérico, laços, flores decorativas, tipografia cursiva infantil, imagens que sugiram resultado clínico.",
    cores: [DERIVADOS.marfim.hex, PALETA.champagne.hex, PALETA.nude.hex, PALETA.terracota.hex, PALETA.petroleo.hex]
  },
  {
    id: "azul", esquema: "masculino-azul", nome: "Masculino — Azul", curto: "Azul",
    resumo: "Azul-petróleo profundo como superfície, champagne nas letras, bronze no C e nos metais. Pedra escura, madeira natural, luz arquitetônica.",
    materiais: ["Cartão petróleo com hot stamping champagne", "Bronze escovado", "Pedra escura e madeira natural", "Sarja e lã em tom petróleo"],
    fotografia: "Luz de arquitetura, contraste controlado, ambientes calmos; sem clichês de barbearia, sem pose de força.",
    evitar: "Navalhas, caveiras, couro envelhecido, preto absoluto, tipografia pesada ou ‘industrial’.",
    cores: [DERIVADOS.petroleoNoite.hex, PALETA.petroleo.hex, PALETA.bronze.hex, PALETA.champagne.hex, PALETA.taupe.hex]
  }
];

export const INSTITUCIONAL = {
  nome: "Institucional — Bronze",
  resumo: "O bronze é o material comum aos dois universos. A versão institucional em bronze e nude funciona sobre champagne e sobre petróleo, para documentos, comunicados e peças que falam com todas as pessoas.",
  regras: [
    ["Feminino — Claro", "Peças e canais com atmosfera clara: papelaria, embalagens e ambientes da linha clara."],
    ["Masculino — Azul", "Peças e canais com atmosfera azul: fachada noturna, linha azul de embalagens, telas escuras."],
    ["Institucional", "Documentos, contratos, comunicados, eventos, assinatura de e-mail e qualquer peça que represente a empresa como um todo."],
    ["Navegação", "Os universos são caminhos estéticos, não filtros de gênero: ninguém é direcionado por identidade, e ambos ficam sempre acessíveis."]
  ]
};

/** Cores oficiais com dados técnicos calculados. */
export const CORES = Object.values(PALETA).map((t) => ({
  ...t,
  rgb: rgbTexto(t.hex),
  hsl: hsl(t.hex),
  texto: contraste(t.hex, "#FFFFFF") >= contraste(t.hex, PALETA.petroleo.hex) ? "#FFFFFF" : PALETA.petroleo.hex
}));
export { DERIVADOS, ESQUEMAS };

export const TIPOGRAFIA = [
  { familia: "Wordmark MeuCabeloMais", uso: "Desenho próprio, ajustado no master e entregue em curvas. Não é uma fonte: nunca redigitar o nome em outra tipografia para substituir o logotipo.", licenca: "Arte da marca" },
  { familia: "Bodoni Moda", uso: "Títulos, citações e números de destaque. Didone de alto contraste, em diálogo com as serifas do monograma.", licenca: "SIL OFL 1.1" },
  { familia: "Lato", uso: "Texto corrido, interface, legendas e rótulos em caixa alta com espacejamento.", licenca: "SIL OFL 1.1" }
];

/** Itens de decisão: o que a cliente aprova, valida ou informa. [título, status, descrição] */
export const DECISOES = [
  { grupo: "Aprovar", itens: [
    ["Master vetorial da nova marca", "pendente", "Conferir o desenho ajustado à mão: C, dois fios da mecha, nome em três palavras (Meu Cabelo Mais) com pingo do “i” redondo."],
    ["Versão Feminino — Claro", "pendente", "Petróleo + terracota sobre marfim, a partir da versão clara enviada. Alternativa: tom sobre tom (terracota e bronze)."],
    ["Versão Masculino — Azul", "pendente", "Champagne + bronze sobre azul-petróleo."],
    ["Assinatura institucional em bronze", "pendente", "Mesma peça sobre champagne e sobre petróleo."],
    ["Assinatura horizontal e símbolo reduzido", "pendente", "Derivações para testeiras, cabeçalhos, favicon e avatar."],
    ["Grafia do nome", "pendente", "O logotipo agora escreve “Meu Cabelo Mais” em três palavras. Confirmar se textos, domínio e @ seguem “Meu Cabelo Mais” ou “MeuCabeloMais”."],
    ["Tipografia de apoio", "pendente", "Bodoni Moda (títulos) e Lato (texto), ambas OFL, hospedadas localmente."],
    ["Tagline", "pendente", "Escolher uma entre as propostas ou seguir sem tagline."]
  ] },
  { grupo: "Validar", itens: [
    ["Segmento e oferta", "pendente", "Saúde, bem-estar, cosméticos, salão, clínica, terapias, e-commerce ou misto."],
    ["Textos de serviços e limites regulatórios", "pendente", "Revisão técnica e jurídica obrigatória se houver saúde, diagnóstico, tratamento ou cosmético."],
    ["Uso público do CNPJ e do domínio", "pendente", "Dados declarados pelo proprietário em material/info.txt; confirmar antes de publicar."],
    ["Fotos reais, equipe e autorizações de imagem", "pendente", "Até lá, nenhuma pessoa é apresentada como cliente ou profissional real."]
  ] },
  { grupo: "Informar", itens: [
    ["Endereço, telefone, WhatsApp, e-mail e redes", "pendente", "Todos os campos de contato aparecem como placeholders identificados."],
    ["Medidas físicas", "pendente", "Fachada, letreiro, recepção, embalagens, uniformes e sinalização."],
    ["Fornecedores e orçamento", "pendente", "Provas de cor, hot stamping, bordado e metal."],
    ["Agendamento, analytics, cookies e política de privacidade", "pendente", "Necessários antes de qualquer formulário ou rastreamento."]
  ] },
  { grupo: "Validação técnica", itens: [
    ["Referência preservada", "validado", "PNG original arquivado sem edição, SHA-256 4571d56c…"],
    ["SVG genuinamente vetorial", "validado", "Paths Bézier, zero imagens embutidas, zero fontes, zero links externos — verificado em todos os arquivos do kit."],
    ["Três motores de renderização", "validado", "librsvg, Inkscape e Chromium produzem a mesma cobertura (diferença média < 0,1%)."],
    ["Seis HEX oficiais nos tokens", "validado", "Testes automatizados conferem paleta, documentação e CSS."],
    ["Licenças tipográficas", "validado", "Bodoni Moda e Lato sob SIL Open Font License, servidas localmente."]
  ] }
];

export const ENTREGAVEIS = [
  ["Kit institucional completo", "Todos os SVGs, PDF e EPS para fornecedores, PNGs transparentes, ícones e favicons.", "/downloads/kit-institucional-meu-cabelo-mais.zip"],
  ["Kit Feminino — Claro", "Assinaturas, monograma e ícone da versão clara em SVG, PDF e PNG.", "/downloads/kit-feminino-claro-meu-cabelo-mais.zip"],
  ["Kit Masculino — Azul", "Assinaturas, monograma e ícone da versão azul em SVG, PDF e PNG.", "/downloads/kit-masculino-azul-meu-cabelo-mais.zip"],
  ["Manual de marca", "PDF A4 diagramado com regras, exemplos e pendências.", "/downloads/manual-meu-cabelo-mais.pdf"],
  ["Apresentação", "Deck 16:9 em PDF para reunião e projeção.", "/downloads/apresentacao-meu-cabelo-mais.pdf"],
  ["Aplicações", "Simulações em alta resolução com inventário de origem, universo e situação.", "/aplicacoes/"]
];

export const PROXIMOS_PASSOS = [
  ["Aprovar o master vetorial", "Vetor, versões clara e azul, institucional e grafia."],
  ["Discovery comercial", "Segmento, público, oferta e diferenciais."],
  ["Dados reais", "Contatos, equipe, endereço e textos legais."],
  ["Fornecedores e provas", "Orçamentos, amostras físicas e provas de cor."],
  ["Artes-finais", "Arquivos de produção peça a peça, com medidas aprovadas."]
];

export const CRITERIOS_UNIVERSO = {
  legibilidade: "Contraste da assinatura e do texto em uso real",
  reproducao: "Fidelidade em impressão, metal, bordado e tela",
  custo: "Viabilidade de acabamentos e materiais",
  coerencia: "Aderência à referência e à paleta"
};
