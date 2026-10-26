# Validação e pendências

O painel interativo equivalente está em `/decisoes/` (fonte: `src/content/marca.mjs`).

## Para aprovação da cliente

- Atmosfera principal: Editorial Silver (recomendada), Deep Signature ou Soft Ritual.
- Assinatura horizontal e wordmark isolado (variantes propostas).
- Padrão gráfico do monograma e tipografia de apoio Lato.
- Tagline: escolher entre as cinco propostas ou seguir sem tagline.
- Uso ou descarte da alternativa “Meu Cabelo +” (`material/tentativas/`).

## Dados que só a cliente pode fornecer

- Modelo de operação, oferta, público prioritário e região.
- Contatos e canais oficiais (telefone, e-mail, WhatsApp, redes, endereço).
- Equipe e funções (crachás, cartões, assinaturas de e-mail).
- Confirmação de uso público do CNPJ `69.781.073/0001-64` e do domínio `meucabelomais.com.br` (declarados em `material/info.txt`).
- Medidas de fachada, testeira, recepção, embalagens e uniformes.
- Política de privacidade antes de qualquer formulário.

## Já verificado neste projeto

- Master preservado (SHA-256 conferido nos testes).
- Wordmark em curvas comparado ao master em librsvg e Chromium.
- Contrastes WCAG das combinações de cor da paleta (manual, página 26).
- Reduções digitais renderizadas e exibidas em tamanho natural.
- Site sem rolagem horizontal, sem erros de console e sem recursos quebrados nas 6 rotas × 6 viewports (`npm run qa`).

## Limites atuais

- Todas as aplicações são **simulações conceituais**. Cenas 3D são renders originais; fachada, recepção e retrato partem de bases geradas por IA, sem marca, com o logotipo aplicado depois.
- Nenhuma embalagem tem produto, fórmula, volume ou alegação; rotulagem exigirá revisão técnica e regulatória.
- Letreiros exigem projeto de fixação, elétrica, resistência ao tempo e aprovação municipal.
- CMYK é referência por perfil ICC; não há prova física nem correspondência Pantone.
- A landing comercial é um protótipo sem formulário, sem contatos e sem serviços.
- Revisão jurídica/regulatória obrigatória se a operação incluir saúde, diagnóstico, tratamento ou produto cosmético.

## Sequência recomendada

1. Aprovar direção, variantes, padrão e tagline.
2. Discovery comercial e jurídico.
3. Inserir dados reais e configurar canais.
4. Cotar fornecedores e produzir amostras.
5. Aprovar provas físicas e digitais.
6. Fechar artes-finais peça a peça.
