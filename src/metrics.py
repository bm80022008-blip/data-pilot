import pandas as pd

# Filtra apenas as linhas em que a coluna "status" é igual a "concluido"
def filtrar_concluidos(df):
    return df[df["status"] == "concluido"]

# Soma os "concluidos" com a coluna receita 
def receita_total(df):
    concluidos = filtrar_concluidos(df)
    return round(float(concluidos["receita"].sum()), 2)

# Selciona os "concluidos" e verifica quantos "pedido_id" únicos existem
def total_pedidos(df):
    concluidos = filtrar_concluidos(df)
    return int(concluidos["pedido_id"].nunique())

# "receita total" mais a quantidade de pedidos de concluidos
def ticket_medio(df):
    pedidos = total_pedidos(df)
    if pedidos == 0:
        return 0.0
    return round(receita_total(df) / pedidos, 2)

# Seleciona os "concluidos" e verifica quantos "cliente_id" únicos existem 
def clientes_unicos(df):
    concluidos = filtrar_concluidos(df)
    return int(concluidos["cliente_id"].nunique())

# Conta quantas linhas tem "status == cancelado", dividi pelo total de linhas (len(df)) e multiplica por 100 para virar porcentagem
def taxa_cancelamento(df):
    if len(df) == 0:
        return 0.0
    cancelados = len (df[df["status"] == "cancelado"])
    return round((cancelados / len(df)) * 100, 2)

# só rode esse teste quando eu executar o metrics.py diretamente; quando o painel importar essas funções depois, não fique imprimindo nada!
if __name__ == "__main__":
    df = pd.read_csv("data/sales_clean.csv", sep=";", decimal=",")
    df["data"] = pd.to_datetime(df["data"])

    print("Receita total: R$", receita_total(df))
    print("Total de pedidos:", total_pedidos(df))
    print("Ticket médio: R$", ticket_medio(df))
    print("Clientes únicos:", clientes_unicos(df))
    print("Taxa de cancelamento:", taxa_cancelamento(df), "%")

