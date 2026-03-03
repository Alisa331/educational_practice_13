import sqlite3

# Создаем подключение к базе данных 

connection = sqlite3.connect('my database.db')
cursor = connection.cursor()


cursor.execute('''
CREATE TABLE IF NOT EXISTS Users (
id INTEGER PRIMARY KEY,
username TEXT NOT NULL,
email TEXT NOT NULL,
age INTEGER
)
''')


##cursor.execute('CREATE INDEX idx_email ON Users (email)')
##
##
##cursor.execute ('UPDATE Users SET age = ? WHERE username = ?', (29, 'newuser'))
##cursor.execute('INSERT INTO Users (username, email, age) VALUES (?, ?, ?)', ('newuser', 'newuser@example.com', 28))
##
##cursor.execute ('DELETE FROM Users WHERE username = ?', ('newuser',))

connection.commit()
connection.close()
