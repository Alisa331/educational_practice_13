from tkinter import *
from tkinter import ttk
import sqlite3

# Создаем подключение к базе данных (файл my_database.db будет создан)
connection = sqlite3.connect('my_database_2_tables.db')
connection.execute('PRAGMA foreign_keys = on') # включить внешний ключ для связи стаблицами
cursor = connection.cursor()
# Создаем таблицу Users
cursor.execute('''
CREATE TABLE IF NOT EXISTS Users (
id INTEGER PRIMARY KEY,
username TEXT NOT NULL,
email TEXT NOT NULL,
age INTEGER
)
''')

#cursor.execute('INSERT INTO Users (username, email, age) VALUES (?, ?, ?)', ('Jhon', 'Postman@mail.com', 20) )


cursor.execute('''CREATE TABLE IF NOT EXISTS classes (
            ClassID INTEGER PRIMARY KEY,
            User TEXT,
            job TEXT,
            FOREIGN KEY (User) REFERENCES Users(id)
            )''')

#cursor.execute('''INSERT INTO classes (job) VALUES (?)''', ('Postman',))
#FOREIGN KEY (User) REFERENCES Users(username))

#Получить название таблиц из базы и добавить в переменную для комбобокса
res = cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
TableNames=[]
for name in res.fetchall():
    print(name[0])
    TableNames.append(name)


# Сохраняем изменения и закрываем соединение
connection.commit()
connection.close()

#Считываем значения из полей и вставляем в таблицу Users
def read_values_from_entry_insert_values_into_database():
    connection = sqlite3.connect('my_database_2_tables.db')
    cursor = connection.cursor()
    cursor.execute('INSERT INTO Users (username, email, age) VALUES (?, ?, ?)', (str(name_entry.get()),
                                                                                 str(email_entry.get()),
                                                                                 int(age_entry.get())))
    connection.commit()
    connection.close()

# Выводим результаты
def read_from_database_output_values_in_TextWidget():
    selection = combobox.get()
    print(selection)
    connection = sqlite3.connect('my_database_2_tables.db')
    cursor = connection.cursor()
    cursor.execute(f'SELECT * FROM {selection}')
    users = cursor.fetchall()
    
    
    for user in users:
        print(user)
        t.insert(END, str(user)+'\n')
    connection.commit()
    connection.close()
#Очистка
def clear_function():
    t.delete('1.0',END)

root = Tk()



Label(root, text="Data Base").pack()
Label(root, text="input Name").pack()

username = StringVar(root, value='Ivan')
name_entry=Entry(root, text=username)
name_entry.pack()

Label(root, text="input E-mail").pack()
email = StringVar(root, value='ivan@example.com')
email_entry=Entry(root, text=email)
email_entry.pack()

Label(root, text="input Age").pack()
age = StringVar(root, value='18')
age_entry=Entry(root, text=age)
age_entry.pack()

Button(root, text="Input in Database", command=read_values_from_entry_insert_values_into_database).pack()
Button(root, text="Output from Data Base", command=read_from_database_output_values_in_TextWidget).pack()

t=Text(root, width=60, height=10)
scroll = Scrollbar(root,command=t.yview)
scroll.pack(side=RIGHT, fill=Y)
t.config(yscrollcommand=scroll.set)
t.pack()

Button(root, text="Clear", command=clear_function).pack(side=LEFT)
Button(root, text="Quit", command=root.destroy).pack(side=RIGHT)

combobox = ttk.Combobox(values=TableNames, state="readonly")
combobox.current(0)
combobox.pack()

 

root.mainloop()
