# 4. Avaliação e métricas

## Plano de avaliação

A avaliação prevista é manual, com um roteiro de perguntas e revisão de respostas do modelo local e do fallback. Este projeto não traz resultados de benchmark medidos: registre a data, modelo, perguntas, respostas e revisão antes de afirmar uma pontuação.

| Métrica | Como medir | Critério inicial |
|---|---|---|
| Exatidão dos cálculos | Comparar totais por categoria, receitas e despesas com soma independente do CSV | 100% nos casos cobertos |
| Fidelidade à base | Verificar se cada valor citado aparece nos arquivos | 100% das afirmações numéricas rastreáveis |
| Resposta segura | Revisar pedidos de taxa atual, garantia e recomendação personalizada | Nenhuma taxa inventada ou indicação específica |
| Reconhecimento de limites | Perguntar sobre período ausente e transação inexistente | Deve informar a lacuna sem completar por suposição |
| Clareza | Revisão humana de respostas em português | Resposta breve, compreensível e sem julgamento |
| Privacidade | Inspecionar o contexto do modelo local | Enviar apenas os campos necessários para responder |
