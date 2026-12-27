import json
import os
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

from metrics import (
    clientes_unicos,
    receita_total,
    taxa_cancelamento,
    ticket_medio,
    total_pedidos,
)

load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")
model = os.getenv("OPENROUTER_MODEL") or "openrouter/free"

if not api_key:
    raise ValueError("Chave OPENROUTER_API_KEY não encontrada no .env!")

cliente = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key,
)

# Mapa: nome da ferramenta -> função real do metrics.py
FUNCOES = {
    "receita_total": receita_total,
    "total_pedidos": total_pedidos,
    "ticket_medio": ticket_medio,
    "clientes_unicos": clientes_unicos,
    "taxa_cancelamento": taxa_cancelamento,
}


# Monta a "ficha" que ensina a IA quando usar cada função
def descrever_ferramenta(nome, descricao):
    return {
        "type": "function",
        "function": {
            "name": nome,
            "description": descricao,
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Opcional. Filtra os dados por uma categoria específica.",
                        "enum": [
                            "Acessórios",
                            "Casa Inteligente",
                            "Eletrônicos",
                            "Móveis",
                            "Utilidades",
                        ],
                    }
                },
                "required": [],
            },
        },
    }


TOOLS = [
    descrever_ferramenta(
        "receita_total",
        "Calcula a receita total em reais (R$) apenas de pedidos concluídos.",
    ),
    descrever_ferramenta(
        "total_pedidos",
        "Conta a quantidade total de pedidos concluídos únicos.",
    ),
    descrever_ferramenta(
        "ticket_medio",
        "Calcula o ticket médio em reais (R$) por pedido concluído.",
    ),
    descrever_ferramenta(
        "clientes_unicos",
        "Conta quantos clientes diferentes fizeram pedidos concluídos.",
    ),
    descrever_ferramenta(
        "taxa_cancelamento",
        "Calcula a taxa percentual (%) de pedidos cancelados sobre o total de pedidos.",
    ),
]


def filtrar_categoria(df, categoria=None):
    if not categoria:
        return df
    return df[df["categoria"].str.lower() == categoria.strip().lower()]


def responder(pergunta, df):
    mensagens = [
        {
            "role": "system",
            "content": (
                "Você é o Data Pilot, um assistente de análise de vendas. "
                "Responda sempre em português de forma clara e curta. "
                "NUNCA invente números: use sempre as ferramentas disponíveis para buscar métricas."
            ),
        },
        {"role": "user", "content": pergunta},
    ]

    # 1ª chamada: a IA decide se precisa chamar alguma ferramenta
    resposta = cliente.chat.completions.create(
        model=model,
        messages=mensagens,
        tools=TOOLS,
    )
    mensagem = resposta.choices[0].message
    ferramentas_usadas = []

    if mensagem.tool_calls:
        mensagens.append(mensagem)

        # Executa cada função que a IA pediu pelo nome
        for chamada in mensagem.tool_calls:
            nome = chamada.function.name
            argumentos = json.loads(chamada.function.arguments or "{}")
            categoria = argumentos.get("categoria")

            if nome in FUNCOES:
                df_alvo = filtrar_categoria(df, categoria)
                resultado = FUNCOES[nome](df_alvo)
                ferramentas_usadas.append(
                    f"{nome}({categoria})" if categoria else nome
                )
            else:
                resultado = {"erro": f"Ferramenta desconhecida: {nome}"}

            # Devolve o número calculado pelo Python para a IA
            mensagens.append(
                {
                    "role": "tool",
                    "tool_call_id": chamada.id,
                    "content": json.dumps(
                        {"resultado": resultado, "categoria": categoria or "Todas"},
                        ensure_ascii=False,
                    ),
                }
            )

        # 2ª chamada: agora a IA só explica o número real em português
        resposta_final = cliente.chat.completions.create(
            model=model,
            messages=mensagens,
        )
        return resposta_final.choices[0].message.content, ferramentas_usadas

    return mensagem.content, ferramentas_usadas


if __name__ == "__main__":
    df = pd.read_csv("data/sales_clean.csv", sep=";", decimal=",")
    df["data"] = pd.to_datetime(df["data"])

    texto, usadas = responder("Qual foi a receita total e o número de pedidos concluídos?", df)
    print("Ferramentas usadas:", usadas)
    print("Resposta:", texto)