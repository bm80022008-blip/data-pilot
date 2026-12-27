import pandas as pd 

df = pd.read_csv("data/sales.csv")

# print(df.info())
print(df["status"].value_counts())
print("Duplicados:", df.duplicated().sum())

# Conversão da colunda "data" para data de verdade 
df["data"] = pd.to_datetime(df["data"])

# Padronizar o status
df["status"] = df["status"].str.strip().str.lower()

# Remover duplicadas
df = df.drop_duplicates()

# Criando uma nova coluna 
df["receita"] = df["quantidade"] * df["preco_unitario"]

# Salvar o arquivo limpo 
df.to_csv("data/sales_clean.csv", index=False, sep=";", decimal=",")

print(df["status"].value_counts())
print("Salvo com:", len(df), "linhas!")
