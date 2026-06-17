import pyodbc

conn = pyodbc.connect(
    "DRIVER={SQL Server};"
    "SERVER=LAPTOP-B5SFMCPU\\SQLEXPRESS;"
    "DATABASE=music_recommendation;"
    "Trusted_Connection=yes;"
)

cursor = conn.cursor()

print("Connected Successfully")
