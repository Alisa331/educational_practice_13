from tkinter import *
from tkinter import ttk
import sqlite3


connection = sqlite3.connect('my_database.db')
cursor = connection.cursor()
cursor.execute('SELECT * FROM Users')
users = cursor.fetchall()
connection.commit()
connection.close()


root = Tk()
root.title("TABLE")
root.geometry("335x300") 
root.rowconfigure(index=0, weight=1)
root.columnconfigure(index=0, weight=1)
# определяем данные для отображения
 
# определяем столбцы
columns = ("N","name", "email","age")
 
tree = ttk.Treeview(columns=columns, show="headings")
tree.grid(row=0, column=0, sticky="nsew")
 
# определяем заголовки
tree.heading("N", text="Номер")
tree.heading("name", text="Имя")
tree.heading("age", text="Возраст") 
tree.heading("email", text="Email")
# определяем ширину заголовков
tree.column("#1", stretch=NO, width=50)
tree.column("#2", stretch=NO, width=60)
tree.column("#3", stretch=NO, width=150)
tree.column("#4", stretch=NO, width=55) 

# добавляем данные
for person in users:
    tree.insert("", END, values=person)
 

# добавляем вертикальную прокрутку
scrollbar = ttk.Scrollbar(orient=VERTICAL, command=tree.yview)
tree.configure(yscroll=scrollbar.set)
scrollbar.grid(row=0, column=1, sticky="ns")

root.mainloop()