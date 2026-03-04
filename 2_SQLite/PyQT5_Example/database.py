import sqlite3


def FIO(text):
    error = False
    for n in "1234567890":
        if n in text:
            error = True
            break
    else:
        error = not len(text.split()) == 3 

    return mark(text), error

def Number(text):
    try:
        int(text)
        error = False
    except:
        error = True
    return text, error

def Data(text):
    try:
        error = False
        arr = text.split("-")
        for elem in arr:
            if int(elem) <= 0:
                error = True
                break
        else:
            _, month, day = arr
            if int(month) > 12:
                error = True
            elif int(day) > 31:
                error = True
    except:
        error = True

    return mark(text), error

def Bool(text):
    return text, True if text not in ["0", "1"] else False

def Text(text):
    return mark(text),  len(text) <= 0 

def mark(text:str): #return "text"
    return f'"{text}"'


class Database:
    name_db = "database.db"
    tables = ["pacient", "air_passengers", "pupsiki"] # retired - уволившийся
    current_table = "pacient"
    fields = {
        "pacient": ["Номер медполиса", "Номер участка", "ФИО пациента", "Дата рождения", "Пол(мужской)", "Диагноз", "Дата посещения"],
        "air_passengers": ["Наименование_предприятия", "Город_назначения", "Страна", "Номер_рейса", "Дата_вылета", "Фамилия", "Класс_места"],
        "pupsiki": ["Населенный_пункт", "Область", "Национальность", "Вес", "Рост", "Дата_рождения", "Фамилия", "Имя", "Отчество"]
    }
    fields_real = {
        "pacient": ["Номер_медполиса", "Номер_участка", "ФИО_пациента", "Дата_рождения", "Пол_мужской", "Диагноз", "Дата_посещения"],
        "air_passengers": ["Наименование_предприятия", "причина_увольнения", "Дата_увольнения", "номер_приказа", "Табельный_номер_уволенного", "ФИО"],
        "pupsiki": ["Населенный_пункт", "Область", "Национальность", "Вес", "Рост", "Дата_рождения", "Фамилия", "Имя", "Отчество"]
    }
    fields_type = {
        "pacient": [Number, Number, FIO, Data, Bool, Text, Data],
        "air_passengers": [Text, Text, Text, Number, Data, Text, Text],
        "pupsiki":[Text, Text, Text, Text, Text, Data, Text, Text, Text]
    }
    primary_key = {
        "pacient": "Номер_медполиса",
        "air_passengers": "Наименование_предприятия",
        "pupsiki": "Населенный_пункт"
    }

    
    def get_index_primary_key(self):
        return self.fields_real[self.current_table].index(self.primary_key[self.current_table])
        


    def get(self):
        sqlite_connection = sqlite3.connect(self.name_db)
        connection = sqlite_connection
        cursor = connection.cursor()

        query = f'select * from {self.current_table};'

        cursor.execute(query)
        records = cursor.fetchall()
        cursor.close()
        connection.close()
        return records

    def insert(self, row):
        sqlite_connection = sqlite3.connect(self.name_db)
        connection = sqlite_connection
        cursor = connection.cursor()
        error = False
        try:
            
            query = f'''replace into {self.current_table} values ({row});'''
            
            cursor.execute(query)
            connection.commit()
        except sqlite3.Error as e:
            print(e)
            error = True
        finally:
            cursor.close()
            connection.close()
        return error
    
    def delete(self, wheres:list):
        sqlite_connection = sqlite3.connect(self.name_db)
        connection = sqlite_connection
        cursor = connection.cursor()
        error = False
        try:
            for i in range(len(wheres)):
                query = f'''delete from {self.current_table} where {self.primary_key[self.current_table]}="{wheres[i]}";'''

                cursor.execute(query)
                connection.commit()
        except sqlite3.Error as e:
            print(e)
            error = True
        finally:
            cursor.close()
            connection.close()
        return error

    
