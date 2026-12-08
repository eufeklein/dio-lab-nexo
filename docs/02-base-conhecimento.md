# 2. Base de conhecimento

O protótipo usa os arquivos do Lab, copiados para `data/` sem alterar os originais anexados.

| Arquivo | Campos usados | Uso | Limites |
|---|---|---|---|
| `transacoes.csv` | data, descrição, categoria, valor, tipo | Totais do painel e consultas sobre registros | 10 lançamentos em outubro de 2025; uma única competência |
| `perfil_investidor.json` | perfil, objetivo, reserva, aceitação de risco, metas | Contexto demonstrativo e progresso da reserva | Perfil fictício; prazo da reserva registrado como junho de 2026 |
| `produtos_financeiros.json` | nome, categoria, risco, rentabilidade, aporte mínimo | Catálogo para explicar que há opções de tipos diferentes | Rentabilidades são exemplos do arquivo e não foram verificadas como atuais |
| `historico_atendimento.csv` | data, canal, tema, resumo, resolvido | Consulta de assuntos já tratados no exemplo | Não comprova situação atual do cliente |

## Regras de interpretação

- Valores monetários do CSV são números decimais em reais.
- Apenas linhas com `tipo=saida` entram nos gastos; apenas `tipo=entrada` entra nas receitas.
- Categorias seguem os rótulos cadastrados no CSV.
- Não estimar saldo bancário: o patrimônio informado no JSON é apresentado como patrimônio informado, não como saldo disponível.
- Não inferir progresso de metas sem saldo informado para elas.
- O catálogo não é uma cotação de mercado e seus percentuais não podem ser apresentados como atuais.
