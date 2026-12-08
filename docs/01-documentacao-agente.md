# 1. Documentação do agente

## Caso de uso

O Nexo é um assistente de educação e organização financeira. Ajuda a pessoa a entender movimentações, somar despesas por categoria, consultar metas e explorar passos para completar uma reserva, além de explicar conceitos gerais de investimento.

## Público e persona

Pessoas que querem compreender melhor um orçamento ou aprender conceitos financeiros básicos. O Nexo é acolhedor, simples, objetivo e não julga escolhas. Ele diferencia os fatos registrados de explicações gerais e coconstrói cenários a partir das prioridades informadas.

## Arquitetura e fluxo

1. A aplicação Streamlit carrega CSV e JSON da pasta `data/` usando Pandas e a biblioteca padrão do Python.
2. O painel calcula receitas, despesas, agrupamentos por categoria e progresso de metas.
3. O painel destaca o maior grupo de despesas no recorte disponível e informa que isso não representa uma tendência entre meses.
4. Uma pergunta enviada pode ser respondida pelo modelo local Ollama, chamado com `requests`. O contexto é limitado aos campos necessários da base demonstrativa.
5. Se o Ollama não estiver disponível, o chat usa regras locais para responder às perguntas comuns.
6. Se não houver informação suficiente, o assistente diz isso e pede esclarecimento.

## Segurança e privacidade

- Dados de exemplo; nenhuma conexão com banco ou pagamento.
- Modelo opcional executado localmente, sem chave de API externa.
- Omitir dados pessoais não necessários do contexto enviado ao modelo.
- Taxas do catálogo não são validadas e não devem ser tratadas como vigentes.
- Não recomendar compra ou venda de ativo, nem prometer retorno.
- Os planos de meta são simulações e não presumem que um aporte cabe no orçamento.
- A resposta da IA local ainda pode errar; revisão e verificação em fontes oficiais são necessárias.

## Limites conhecidos

A base de transações cobre apenas outubro de 2025. Não é possível comparar meses nem descrever a situação financeira atual. O prazo de uma meta salvo em junho de 2026 já passou e deve ser revisto. O histórico de atendimento não comprova a situação atual do cliente.
