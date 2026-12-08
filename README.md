# 🤖 Nexo — Assistente de Educação Financeira

## Contexto

O Nexo é um assistente financeiro educativo criado para o desafio da DIO. Ele ajuda a pessoa usuária a entender transações e despesas, consultar um perfil demonstrativo e aprender conceitos básicos de investimento.

A aplicação usa os arquivos mockados da pasta `data/` como base de conhecimento. O chat pode se conectar a um modelo local pelo Ollama; se o modelo não estiver disponível, usa respostas locais por regras.

## O que o projeto entrega

### 1. Documentação do agente

O caso de uso, o público, o tom de voz, o fluxo e os limites estão em [`docs/01-documentacao-agente.md`](docs/01-documentacao-agente.md).

### 2. Base de conhecimento

Os dados de demonstração estão na pasta `data/` e são carregados pela aplicação Streamlit.

| Arquivo | Formato | Conteúdo |
|---|---|---|
| `transacoes.csv` | CSV | Histórico de movimentações financeiras |
| `historico_atendimento.csv` | CSV | Atendimentos anteriores do cenário de exemplo |
| `perfil_investidor.json` | JSON | Perfil, objetivo, reserva e metas demonstrativas |
| `produtos_financeiros.json` | JSON | Catálogo demonstrativo de produtos financeiros |

A estratégia e as limitações dos dados estão em [`docs/02-base-conhecimento.md`](docs/02-base-conhecimento.md).

### 3. Prompts do agente

O prompt do sistema, exemplos de conversa e tratamento de casos limite estão em [`docs/03-prompts.md`](docs/03-prompts.md).

### 4. Aplicação funcional

O protótipo foi feito com Streamlit. Ele mostra indicadores, gastos por categoria, metas, transações e um chat interativo. A aplicação está em [`src/app.py`](src/app.py).

### 5. Avaliação e métricas

O roteiro de avaliação e as métricas estão em [`docs/04-metricas.md`](docs/04-metricas.md). O documento descreve como avaliar o assistente e não declara resultados de testes ainda não realizados.

### 6. Pitch

O roteiro de apresentação de aproximadamente três minutos está em [`docs/05-pitch.md`](docs/05-pitch.md).

## Como Executar

### 1. Instalar Python

Instale Python 3.11 ou superior.

### 2. Instalar as dependências

Abra o PowerShell na pasta raiz do projeto (a pasta que contém `requirements.txt`) e execute:

```powershell
python -m pip install -r requirements.txt
```

Se o Windows não reconhecer `python`, tente o lançador `py`:

```powershell
py -m pip install -r requirements.txt
```

### 3. Instalar Ollama (opcional)

Baixe o Ollama em [ollama.com](https://ollama.com), instale e baixe o modelo:

```bash
ollama pull gpt-oss
```

Se o serviço do Ollama não iniciar automaticamente, abra outro terminal e execute `ollama serve`. Mantenha o serviço ativo enquanto usa o Nexo.

Sem o Ollama, a interface e as respostas locais por regras continuam funcionando.

### 4. Rodar o Nexo

Na mesma pasta do projeto, inicie o Streamlit pelo Python:

```powershell
python -m streamlit run .\src\app.py
```

Se estiver usando `py` no passo de instalação, execute:

```powershell
py -m streamlit run .\src\app.py
```

Usar `python -m streamlit` evita depender de o comando `streamlit` estar configurado no PATH do Windows.

O Streamlit abrirá a aplicação no navegador. Se isso não acontecer, acesse o endereço local exibido no terminal, normalmente `http://localhost:8501`.

## Funcionalidades

- Indicadores de patrimônio informado, receitas e despesas.
- Gráfico de despesas agrupadas por categoria.
- Tabela com as transações do arquivo CSV.
- Metas demonstrativas com aviso quando o prazo registrado já passou.
- Chat que usa Ollama local quando disponível e faz fallback para regras locais.
- Respostas educativas sobre transações, gastos, perfil e conceitos de investimento.

## Segurança e limitações

- Os arquivos representam um cenário fictício, não uma conta real.
- As transações cobrem outubro de 2025; não permitem comparar meses ou descrever a situação financeira atual.
- O prazo salvo para a meta de reserva é junho de 2026; a interface avisa que essa informação deve ser revisada.
- As taxas no catálogo são exemplos não verificados e podem estar desatualizadas.
- O Nexo não recomenda compra ou venda de ativos, não promete retorno e não substitui orientação profissional.
- O modelo local pode errar. As instruções e a base reduzem o risco de respostas inventadas, mas não garantem ausência de alucinações.

## Ferramentas utilizadas

- Python
- Streamlit
- Pandas
- Requests
- Ollama (opcional, para executar um modelo local)

## Estrutura do projeto

```text
.
├── .streamlit/
│   └── config.toml
├── README.md
├── requirements.txt
├── data/
│   ├── historico_atendimento.csv
│   ├── perfil_investidor.json
│   ├── produtos_financeiros.json
│   └── transacoes.csv
├── docs/
│   ├── 01-documentacao-agente.md
│   ├── 02-base-conhecimento.md
│   ├── 03-prompts.md
│   ├── 04-metricas.md
│   ├── 05-pitch.md
│   └── visao-do-produto.md
└── src/
    └── app.py
```

## Referências do desafio

- [Repositório base da DIO — Assistente Financeiro Inteligente](https://github.com/digitalinnovationone/dio-lab-bia-do-futuro)
- [Repositório de exemplo indicado no exercício](https://github.com/falvojr/dio-lab-bia-do-futuro)

A identidade visual, o nome, os textos e a implementação do Nexo foram elaborados de forma própria.
