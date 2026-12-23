import pandas as pd 

df = pd.read_csv('data/vendas.csv', sep = ';')

print(df.head())
df.info()