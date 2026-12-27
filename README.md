# data-pilot
Painel de vendas em Python que interage com um agente de IA.

## 1. O que o Data Pilot faz e de onde vêm os dados

O **Data Pilot** é um painel de vendas interativo em Python (**Streamlit** + **Plotly**) com dois menus: um **Painel** (5 cards de métricas, filtro por categoria e gráficos) e um **Chat com a IA** conectado ao **OpenRouter** (`openrouter/free`). A regra principal do projeto é simples: **o Python calcula, a IA só explica** — evitando que o modelo invente números.

Os dados vêm da planilha de **500 vendas** do desafio Data Pilot da DIO. O arquivo `src/preprocess.py` mostra o processo de limpeza feito sobre o `data/sales.csv` original (conversão de datas, padronização de `status`, remoção de duplicados e criação da coluna `receita`), e o repositório já traz o resultado limpo em `data/sales_clean.csv` (separador `;` e decimal `,`).

## 2. Como instalar, configurar o .env e rodar

1. Crie e ative o ambiente virtual (no Windows/PowerShell):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. Instale as bibliotecas:
   ```powershell
   pip install -r requirements.txt
   ```
3. Copie `.env.example` para `.env`, coloque sua chave gratuita do [OpenRouter](https://openrouter.ai) em `OPENROUTER_API_KEY` e mantenha `OPENROUTER_MODEL=openrouter/free`. *(O `.env` está no `.gitignore` para não ir para o GitHub.)*
4. Rode o aplicativo:
   ```powershell
   streamlit run src/app.py
   ```

## 3. As ferramentas que a IA pode chamar e a melhoria escolhida

Em `src/llm.py`, as funções de `src/metrics.py` são descritas como ferramentas (`tools`) para a IA escolher qual chamar pelo nome. Todas aceitam o filtro opcional `categoria`:

- `receita_total`: soma da receita de pedidos concluídos;
- `total_pedidos`: quantidade de pedidos concluídos únicos;
- `ticket_medio`: receita total dividida pelos pedidos concluídos;
- `clientes_unicos`: clientes diferentes com pedido concluído;
- `taxa_cancelamento`: percentual de pedidos cancelados sobre o total da base.

**Melhorias escolhidas:** adição de um segundo gráfico interativo (**Top 5 cidades que mais vendem**), personalização do tema em `.streamlit/config.toml` e exibição das ferramentas chamadas logo abaixo de cada resposta do chat. Os números do chat foram conferidos com os do painel (ex.: total de `R$ 653.416,96` em `295` pedidos e `Eletrônicos` com `R$ 114.715,39`).

## 4. Prints do painel e de uma conversa respondida pela IA

### **Painel** 

<img width="1889" height="934" alt="image" src="https://github.com/user-attachments/assets/5734e805-210b-4330-80f8-3b187c9dec10" />

### **Conversa com IA** 

<img width="1886" height="916" alt="image" src="https://github.com/user-attachments/assets/e12baab8-acc3-4749-b7e0-af4c3de9b041" />

