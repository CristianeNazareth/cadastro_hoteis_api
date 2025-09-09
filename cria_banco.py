import sqlite3

conecao = sqlite3.connect('./banco.db')
cursor = conecao.cursor()

cria_tabela = "CREATE TABLE IF NOT EXISTS hoteis (hotel_id text PRIMARY KEY, nome text, estrelas real, diaria real, cidade text)"

cria_hotel = "INSERT INTO hoteis VALUES ('cris', 'Cris Hotel', 5.2, 553.15, 'Santa Catarina')"

cursor.execute(cria_tabela)
cursor.execute(cria_hotel)
conecao.commit()
conecao.close()
