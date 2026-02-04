import pandas as pd

# Caminho completo do arquivo
caminho_arquivo = "z/01.FO_Tejo/02.Night_Auditor/Mapa transfer_tours.xlsx"


# Nome da aba
nome_aba = "Mapa_tranfer_tours1"


# Leitura do Excel
relatorio = pd.read_excel(
    caminho_arquivo,
    sheet_name=nome_aba,
    engine="openpyxl")

# Visualização inicial
print(relatorio.head())
print(relatorio.info())

relatorio.describe()