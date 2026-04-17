# -*- coding: utf-8 -*-

import sys
import sqlite3
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *

# Глобальные переменные для роли пользователя
current_role = 'Гость'
current_fio = ''
current_login = ''


class LoginWindow(QDialog):
    """Окно авторизации (открывается первым)"""
    
    def __init__(self):
        QDialog.__init__(self)
        self.setWindowTitle("Авторизация")
        self.setMinimumSize(350, 350)
        self.setupUI()
        
        # Иконка окна
        icon = QIcon()
        icon.addPixmap(QPixmap("import/balandinma_2025.png"))
        self.setWindowIcon(icon)
    
    def setupUI(self):
        layout = QVBoxLayout(self)
        
        # Логотип
        logo_label = QLabel()
        logo_pixmap = QPixmap("import/balandinma_2025.png")
        if not logo_pixmap.isNull():
            logo_pixmap = logo_pixmap.scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            logo_label.setPixmap(logo_pixmap)
            logo_label.setAlignment(Qt.AlignCenter)
            layout.addWidget(logo_label)
        else:
            print("Логотип не найден: import/balandinma_2025.png")
        
        # Заголовок
        title = QLabel("Магазин ПРОДУКТЫ")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #4CAF50; margin: 10px;")
        layout.addWidget(title)
        
        # Форма ввода
        form_layout = QFormLayout()
        self.login_edit = QLineEdit()
        self.login_edit.setPlaceholderText("Введите логин")
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.password_edit.setPlaceholderText("Введите пароль")
        
        form_layout.addRow("Логин:", self.login_edit)
        form_layout.addRow("Пароль:", self.password_edit)
        layout.addLayout(form_layout)
        
        # Кнопки
        button_layout = QHBoxLayout()
        self.ok_btn = QPushButton("Войти")
        self.ok_btn.clicked.connect(self.check_auth)
        self.guest_btn = QPushButton("Войти как гость")
        self.guest_btn.clicked.connect(self.login_as_guest)
        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(self.ok_btn)
        button_layout.addWidget(self.guest_btn)
        button_layout.addWidget(self.cancel_btn)
        layout.addLayout(button_layout)
        
    def check_auth(self):
        """Проверка логина и пароля"""
        login = self.login_edit.text()
        password = self.password_edit.text()
        
        if not login or not password:
            QMessageBox.warning(self, "Ошибка", "Введите логин и пароль")
            return
        
        try:
            cursor.execute("SELECT fio, role FROM users WHERE login = ? AND password = ?", (login, password))
            user = cursor.fetchone()
            
            if user:
                global current_role, current_fio, current_login
                current_role = user[1]
                current_fio = user[0]
                current_login = login
                
                QMessageBox.information(self, "Информация", f"Добро пожаловать, {current_fio}!\nРоль: {current_role}")
                self.accept()
            else:
                QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка авторизации: {e}")
    
    def login_as_guest(self):
        """Вход как гость"""
        global current_role, current_fio, current_login
        current_role = 'Гость'
        current_fio = ''
        current_login = ''
        
        QMessageBox.information(self, "Информация", "Вы вошли как Гость")
        self.accept()


class MainWindow(QMainWindow):
    """Главное окно программы (открывается после авторизации)"""
    
    def __init__(self):
        QMainWindow.__init__(self)
        self.setWindowTitle("Магазин ПРОДУКТЫ")
        self.setMinimumSize(1000, 650)
        self.setupUI()
        self.setupMenu()
        
        # Подключение сигналов
        self.search_edit.textChanged.connect(self.search_products)
        self.country_combo.currentTextChanged.connect(self.search_products)
        self.city_combo.currentTextChanged.connect(self.load_orders)
        
        self.add_product_btn.clicked.connect(self.add_product)
        self.edit_product_btn.clicked.connect(self.edit_product)
        self.del_product_btn.clicked.connect(self.delete_product)
        
        self.add_order_btn.clicked.connect(self.add_order)
        self.edit_order_btn.clicked.connect(self.edit_order)
        self.del_order_btn.clicked.connect(self.delete_order)
        
        # Загрузка данных
        self.load_countries()
        self.load_cities()
        self.search_products()
        self.load_orders()
        self.set_roles_ui()
    
    def setupUI(self):
        """Настройка интерфейса"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        # ========== ЛЕВАЯ ПАНЕЛЬ: Товары ==========
        self.products_group = QGroupBox("Продукты питания")
        products_layout = QVBoxLayout(self.products_group)
        
        # Поиск и фильтр
        filter_widget = QWidget()
        filter_layout = QGridLayout(filter_widget)
        
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Поиск по коду, названию, стране, фирме...")
        filter_layout.addWidget(QLabel("Поиск:"), 0, 0)
        filter_layout.addWidget(self.search_edit, 0, 1)
        
        self.country_combo = QComboBox()
        filter_layout.addWidget(QLabel("Страна:"), 1, 0)
        filter_layout.addWidget(self.country_combo, 1, 1)
        
        products_layout.addWidget(filter_widget)
        
        # Таблица товаров
        self.products_table = QTableWidget()
        self.products_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.products_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.products_table.setAlternatingRowColors(True)
        self.products_table.setColumnCount(5)
        self.products_table.setHorizontalHeaderLabels(["Код", "Наименование", "Страна", "Фирма", "Цена"])
        self.products_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        products_layout.addWidget(self.products_table)
        
        # Кнопки товаров
        btn_layout = QHBoxLayout()
        self.add_product_btn = QPushButton("Добавить товар")
        self.edit_product_btn = QPushButton("Редактировать товар")
        self.del_product_btn = QPushButton("Удалить товар")
        btn_layout.addWidget(self.add_product_btn)
        btn_layout.addWidget(self.edit_product_btn)
        btn_layout.addWidget(self.del_product_btn)
        products_layout.addLayout(btn_layout)
        
        # ========== ПРАВАЯ ПАНЕЛЬ: Заказы ==========
        self.orders_group = QGroupBox("Оптовые заказы")
        orders_layout = QVBoxLayout(self.orders_group)
        
        # Фильтр по городу
        city_widget = QWidget()
        city_layout = QHBoxLayout(city_widget)
        city_layout.addWidget(QLabel("Фильтр по городу:"))
        self.city_combo = QComboBox()
        city_layout.addWidget(self.city_combo)
        city_layout.addStretch()
        orders_layout.addWidget(city_widget)
        
        # Таблица заказов
        self.orders_table = QTableWidget()
        self.orders_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.orders_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.orders_table.setAlternatingRowColors(True)
        self.orders_table.setColumnCount(8)
        self.orders_table.setHorizontalHeaderLabels(
            ["№ заказа", "Код товара", "ФИО", "Адрес", "Город", "Кол-во", "Скидка", "Дата"]
        )
        self.orders_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        orders_layout.addWidget(self.orders_table)
        
        # Кнопки заказов
        orders_btn_layout = QHBoxLayout()
        self.add_order_btn = QPushButton("Добавить заказ")
        self.edit_order_btn = QPushButton("Редактировать заказ")
        self.del_order_btn = QPushButton("Удалить заказ")
        orders_btn_layout.addWidget(self.add_order_btn)
        orders_btn_layout.addWidget(self.edit_order_btn)
        orders_btn_layout.addWidget(self.del_order_btn)
        orders_layout.addLayout(orders_btn_layout)
        
        # Размещение панелей
        main_layout.addWidget(self.products_group, 2)
        main_layout.addWidget(self.orders_group, 3)
        
        # Строка статуса
        self.status_label = QLabel()
        self.statusBar().addWidget(self.status_label)
    
    def setupMenu(self):
        """Настройка меню"""
        menubar = self.menuBar()
        
        # Меню "Файл"
        file_menu = menubar.addMenu("Файл")
        
        self.logout_action = QAction("Сменить пользователя", self)
        self.logout_action.triggered.connect(self.logout)
        file_menu.addAction(self.logout_action)
        
        file_menu.addSeparator()
        
        self.exit_action = QAction("Выход", self)
        self.exit_action.triggered.connect(self.close)
        file_menu.addAction(self.exit_action)
        
        # Меню "Отчеты"
        reports_menu = menubar.addMenu("Отчеты")
        
        self.query1_action = QAction("Немецкие продукты в Саках/Ялта 12 мая", self)
        self.query1_action.triggered.connect(self.show_query1)
        reports_menu.addAction(self.query1_action)
        
        self.query2_action = QAction("Заказы на буквы К или О", self)
        self.query2_action.triggered.connect(self.show_query2)
        reports_menu.addAction(self.query2_action)
    
    def set_roles_ui(self):
        """Настройка интерфейса в зависимости от роли"""
        is_admin = current_role == 'Администратор'
        is_manager = current_role == 'Менеджер'
        is_client = current_role == 'Авторизированный клиент'
        is_guest = current_role == 'Гость'
        
        # Продукты
        self.add_product_btn.setEnabled(is_admin or is_manager)
        self.edit_product_btn.setEnabled(is_admin or is_manager)
        self.del_product_btn.setEnabled(is_admin)
        self.search_edit.setEnabled(not is_client)
        self.country_combo.setEnabled(not is_client)
        
        # Заказы
        self.add_order_btn.setEnabled(is_admin or is_manager or is_client)
        self.edit_order_btn.setEnabled(is_admin or is_manager)
        self.del_order_btn.setEnabled(is_admin)
        
        # Строка статуса
        if is_guest:
            self.status_label.setText("Режим: Гость - только просмотр")
        elif is_client:
            self.status_label.setText(f"Режим: {current_role} - только просмотр товаров и создание заказов")
        else:
            self.status_label.setText(f"Режим: {current_role} - полный доступ")
        
        self.setWindowTitle(f"Магазин ПРОДУКТЫ - {current_role}: {current_fio if current_fio else 'Гость'}")
    
    def load_countries(self):
        """Загрузка списка стран для фильтра"""
        try:
            cursor.execute("SELECT DISTINCT country FROM products WHERE country IS NOT NULL AND country != '' ORDER BY country")
            countries = cursor.fetchall()
            
            self.country_combo.clear()
            self.country_combo.addItem("Все страны")
            for country in countries:
                self.country_combo.addItem(country[0])
        except Exception as e:
            print(f"Ошибка загрузки стран: {e}")
    
    def load_cities(self):
        """Загрузка списка городов для фильтра"""
        try:
            cursor.execute("SELECT DISTINCT city FROM orders WHERE city IS NOT NULL AND city != '' ORDER BY city")
            cities = cursor.fetchall()
            
            self.city_combo.clear()
            self.city_combo.addItem("Все города")
            for city in cities:
                self.city_combo.addItem(city[0])
        except Exception as e:
            print(f"Ошибка загрузки городов: {e}")
    
    def search_products(self):
        """Поиск и отображение товаров"""
        try:
            search_text = self.search_edit.text()
            country = self.country_combo.currentText()
            
            sql = "SELECT * FROM products WHERE 1=1"
            params = []
            
            if search_text:
                sql += " AND (code LIKE ? OR name LIKE ? OR country LIKE ? OR brand LIKE ? OR CAST(price AS TEXT) LIKE ?)"
                like = f"%{search_text}%"
                params.extend([like, like, like, like, like])
            
            if country != "Все страны":
                sql += " AND country = ?"
                params.append(country)
            
            cursor.execute(sql, params)
            data = cursor.fetchall()
            
            self.products_table.setRowCount(len(data))
            for row in range(len(data)):
                for col in range(len(data[row])):
                    if col == 4:  # Цена
                        item = QTableWidgetItem(f"{data[row][col]:.2f} руб.")
                    else:
                        item = QTableWidgetItem(str(data[row][col]))
                    self.products_table.setItem(row, col, item)
            
        except Exception as e:
            print(f"Ошибка поиска товаров: {e}")
    
    def load_orders(self):
        """Загрузка заказов"""
        try:
            city = self.city_combo.currentText()
            
            sql = """SELECT o.order_id, o.product_code, o.fio, o.address, o.city, 
                            o.quantity, o.discount, o.order_date 
                     FROM orders o
                     JOIN products p ON o.product_code = p.code"""
            
            if city != "Все города":
                sql += " WHERE o.city = ?"
                params = [city]
            else:
                params = []
            
            sql += " ORDER BY o.order_date DESC"
            
            cursor.execute(sql, params)
            data = cursor.fetchall()
            
            self.orders_table.setRowCount(len(data))
            for row in range(len(data)):
                for col in range(len(data[row])):
                    if col == 6:  # Скидка
                        item = QTableWidgetItem(f"{data[row][col]}%")
                    else:
                        item = QTableWidgetItem(str(data[row][col]))
                    self.orders_table.setItem(row, col, item)
            
        except Exception as e:
            print(f"Ошибка загрузки заказов: {e}")
    
    def add_product(self):
        """Добавление товара"""
        dialog = ProductDialog()
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            if not data[0]:
                QMessageBox.critical(self, "Ошибка", "Введите код товара")
                return
            try:
                cursor.execute("INSERT INTO products (code, name, country, brand, price) VALUES (?, ?, ?, ?, ?)", data)
                conn.commit()
                self.load_countries()
                self.search_products()
                QMessageBox.information(self, "Информация", "Товар успешно добавлен")
            except sqlite3.IntegrityError:
                QMessageBox.critical(self, "Ошибка", "Товар с таким кодом уже существует")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось добавить товар: {e}")
    
    def edit_product(self):
        """Редактирование товара"""
        row = self.products_table.currentRow()
        if row == -1:
            QMessageBox.critical(self, "Ошибка", "Выберите товар для редактирования")
            return
        
        code = int(self.products_table.item(row, 0).text())
        cursor.execute("SELECT * FROM products WHERE code = ?", (code,))
        product = cursor.fetchone()
        
        dialog = ProductDialog(product)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            try:
                cursor.execute("UPDATE products SET name=?, country=?, brand=?, price=? WHERE code=?",
                               (data[1], data[2], data[3], data[4], data[0]))
                conn.commit()
                self.load_countries()
                self.search_products()
                QMessageBox.information(self, "Информация", "Товар успешно обновлен")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось обновить товар: {e}")
    
    def delete_product(self):
        """Удаление товара"""
        row = self.products_table.currentRow()
        if row == -1:
            QMessageBox.critical(self, "Ошибка", "Выберите товар для удаления")
            return
        
        code = int(self.products_table.item(row, 0).text())
        
        cursor.execute("SELECT COUNT(*) FROM orders WHERE product_code = ?", (code,))
        count = cursor.fetchone()[0]
        
        if count > 0:
            QMessageBox.critical(self, "Ошибка", "Нельзя удалить товар, так как он есть в заказах")
            return
        
        reply = QMessageBox.question(self, "Подтверждение", "Удалить выбранный товар?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            try:
                cursor.execute("DELETE FROM products WHERE code = ?", (code,))
                conn.commit()
                self.load_countries()
                self.search_products()
                QMessageBox.information(self, "Информация", "Товар успешно удален")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось удалить товар: {e}")
    
    def add_order(self):
        """Добавление заказа"""
        dialog = OrderDialog()
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            if not data[0]:
                QMessageBox.critical(self, "Ошибка", "Введите номер заказа")
                return
            try:
                cursor.execute("""INSERT INTO orders (order_id, product_code, fio, address, city, quantity, discount, order_date)
                                  VALUES (?, ?, ?, ?, ?, ?, ?, ?)""", data)
                conn.commit()
                self.load_cities()
                self.load_orders()
                QMessageBox.information(self, "Информация", "Заказ успешно добавлен")
            except sqlite3.IntegrityError:
                QMessageBox.critical(self, "Ошибка", "Заказ с таким номером уже существует")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось добавить заказ: {e}")
    
    def edit_order(self):
        """Редактирование заказа"""
        row = self.orders_table.currentRow()
        if row == -1:
            QMessageBox.critical(self, "Ошибка", "Выберите заказ для редактирования")
            return
        
        order_id = int(self.orders_table.item(row, 0).text())
        cursor.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,))
        order = cursor.fetchone()
        
        dialog = OrderDialog(order)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            try:
                cursor.execute("""UPDATE orders SET product_code=?, fio=?, address=?, city=?, 
                                  quantity=?, discount=?, order_date=? WHERE order_id=?""",
                               (data[1], data[2], data[3], data[4], data[5], data[6], data[7], data[0]))
                conn.commit()
                self.load_cities()
                self.load_orders()
                QMessageBox.information(self, "Информация", "Заказ успешно обновлен")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось обновить заказ: {e}")
    
    def delete_order(self):
        """Удаление заказа"""
        row = self.orders_table.currentRow()
        if row == -1:
            QMessageBox.critical(self, "Ошибка", "Выберите заказ для удаления")
            return
        
        order_id = int(self.orders_table.item(row, 0).text())
        reply = QMessageBox.question(self, "Подтверждение", "Удалить выбранный заказ?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            try:
                cursor.execute("DELETE FROM orders WHERE order_id = ?", (order_id,))
                conn.commit()
                self.load_cities()
                self.load_orders()
                QMessageBox.information(self, "Информация", "Заказ успешно удален")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось удалить заказ: {e}")
    
    def logout(self):
        """Сменить пользователя"""
        self.hide()
        login_win = LoginWindow()
        if login_win.exec_() == QDialog.Accepted:
            self.set_roles_ui()
            self.load_countries()
            self.load_cities()
            self.search_products()
            self.load_orders()
            self.show()
        else:
            self.close()
    
    def show_query1(self):
        """Показать результат запроса 1"""
        try:
            cursor.execute("""
                SELECT o.order_id, o.fio, o.city, p.name, p.country, o.order_date, o.quantity
                FROM orders o
                JOIN products p ON o.product_code = p.code
                WHERE p.country = 'Германия' 
                  AND o.city IN ('Саки', 'Ялта')
                  AND o.order_date = '12.05.2024'
            """)
            result = cursor.fetchall()
            
            if len(result) == 0:
                QMessageBox.information(self, "Результат запроса", "Нет данных, соответствующих запросу")
            else:
                text = "Клиенты, купившие немецкие продукты в Саках и Ялта 12 мая:\n\n"
                for row in result:
                    text += f"Заказ №{row[0]}: {row[1]}, г.{row[2]}, товар: {row[3]}\n"
                QMessageBox.information(self, "Результат запроса 1", text)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка выполнения запроса: {e}")
    
    def show_query2(self):
        """Показать результат запроса 2"""
        try:
            cursor.execute("""
                SELECT o.order_id, o.fio, o.city, p.name, o.quantity, o.order_date, o.discount
                FROM orders o
                JOIN products p ON o.product_code = p.code
                WHERE o.fio LIKE 'К%' OR o.fio LIKE 'О%'
                ORDER BY o.fio
            """)
            result = cursor.fetchall()
            
            if len(result) == 0:
                QMessageBox.information(self, "Результат запроса", "Нет данных, соответствующих запросу")
            else:
                text = "Заказы от клиентов на буквы К или О:\n\n"
                for row in result:
                    text += f"Заказ №{row[0]}: {row[1]}, г.{row[2]}, товар: {row[3]}, дата: {row[5]}\n"
                QMessageBox.information(self, "Результат запроса 2", text)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка выполнения запроса: {e}")


class ProductDialog(QDialog):
    """Диалог добавления/редактирования товара"""
    
    def __init__(self, product_data=None):
        QDialog.__init__(self)
        self.product_data = product_data
        self.setWindowTitle("Товар")
        self.setMinimumSize(350, 250)
        self.setupUI()
        
        if product_data:
            self.load_data()
    
    def setupUI(self):
        layout = QFormLayout(self)
        
        self.code_edit = QLineEdit()
        self.name_edit = QLineEdit()
        self.country_edit = QLineEdit()
        self.brand_edit = QLineEdit()
        self.price_edit = QDoubleSpinBox()
        self.price_edit.setMaximum(999999.99)
        self.price_edit.setPrefix("руб. ")
        
        layout.addRow("Код продукции:", self.code_edit)
        layout.addRow("Наименование:", self.name_edit)
        layout.addRow("Страна-производитель:", self.country_edit)
        layout.addRow("Фирма-производитель:", self.brand_edit)
        layout.addRow("Цена:", self.price_edit)
        
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addRow(button_box)
    
    def load_data(self):
        self.code_edit.setText(str(self.product_data[0]))
        self.name_edit.setText(self.product_data[1])
        self.country_edit.setText(self.product_data[2])
        self.brand_edit.setText(self.product_data[3])
        self.price_edit.setValue(self.product_data[4])
        self.code_edit.setReadOnly(True)
    
    def get_data(self):
        try:
            code = int(self.code_edit.text())
        except:
            code = None
        return (code, self.name_edit.text(), self.country_edit.text(),
                self.brand_edit.text(), self.price_edit.value())


class OrderDialog(QDialog):
    """Диалог добавления/редактирования заказа"""
    
    def __init__(self, order_data=None):
        QDialog.__init__(self)
        self.order_data = order_data
        self.setWindowTitle("Заказ")
        self.setMinimumSize(350, 350)
        self.setupUI()
        
        if order_data:
            self.load_data()
    
    def setupUI(self):
        layout = QFormLayout(self)
        
        self.order_id_edit = QLineEdit()
        self.product_combo = QComboBox()
        self.fio_edit = QLineEdit()
        self.address_edit = QLineEdit()
        self.city_edit = QLineEdit()
        self.quantity_edit = QSpinBox()
        self.quantity_edit.setMinimum(1)
        self.quantity_edit.setMaximum(999999)
        self.discount_edit = QSpinBox()
        self.discount_edit.setMaximum(100)
        self.discount_edit.setSuffix("%")
        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("dd.MM.yyyy")
        
        layout.addRow("Номер заказа:", self.order_id_edit)
        layout.addRow("Товар:", self.product_combo)
        layout.addRow("ФИО клиента:", self.fio_edit)
        layout.addRow("Адрес:", self.address_edit)
        layout.addRow("Город:", self.city_edit)
        layout.addRow("Количество (шт.):", self.quantity_edit)
        layout.addRow("Скидка (%):", self.discount_edit)
        layout.addRow("Дата заказа:", self.date_edit)
        
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addRow(button_box)
        
        self.load_products()
    
    def load_products(self):
        """Загрузка списка товаров в комбобокс"""
        try:
            cursor.execute("SELECT code, name FROM products ORDER BY code")
            products = cursor.fetchall()
            
            self.product_combo.clear()
            for product in products:
                self.product_combo.addItem(f"{product[0]} - {product[1]}", product[0])
        except Exception as e:
            print(f"Ошибка загрузки товаров: {e}")
    
    def load_data(self):
        self.order_id_edit.setText(str(self.order_data[0]))
        
        product_code = self.order_data[1]
        index = self.product_combo.findData(product_code)
        if index >= 0:
            self.product_combo.setCurrentIndex(index)
        
        self.fio_edit.setText(self.order_data[2])
        self.address_edit.setText(self.order_data[3])
        self.city_edit.setText(self.order_data[4])
        self.quantity_edit.setValue(self.order_data[5])
        self.discount_edit.setValue(self.order_data[6])
        self.date_edit.setDate(QDate.fromString(self.order_data[7], "dd.MM.yyyy"))
        self.order_id_edit.setReadOnly(True)
    
    def get_data(self):
        return (int(self.order_id_edit.text()) if self.order_id_edit.text() else None,
                self.product_combo.currentData(),
                self.fio_edit.text(),
                self.address_edit.text(),
                self.city_edit.text(),
                self.quantity_edit.value(),
                self.discount_edit.value(),
                self.date_edit.date().toString("dd.MM.yyyy"))


# ========== ЗАПУСК ПРИЛОЖЕНИЯ ==========

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Настройка стиля
    app.setStyle(QStyleFactory.create("Fusion"))
    palette = app.palette()
    palette.setColor(QPalette.Window, QColor("#F0F0F0"))
    palette.setColor(QPalette.Button, QColor("#E0E0E0"))
    palette.setColor(QPalette.Highlight, QColor("#4CAF50"))
    app.setPalette(palette)
    
    # Шрифт
    font = QFont("Times New Roman", 10)
    app.setFont(font)
    
    # ПОДКЛЮЧЕНИЕ К ВАШЕЙ БАЗЕ ДАННЫХ
    # ВАЖНО: Укажите правильный путь к вашему файлу!
    db_path = r"C:\Users\Алиса\Desktop\продукт"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Проверка наличия таблиц
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [t[0] for t in cursor.fetchall()]
        print("Найденные таблицы:", tables)
        
        if 'products' not in tables or 'orders' not in tables or 'users' not in tables:
            QMessageBox.critical(None, "Ошибка", 
                "В базе данных отсутствуют необходимые таблицы.\n\n"
                "Требуются таблицы: products, orders, users\n\n"
                "Выполните SQL-скрипт для создания таблиц в DBeaver.")
            sys.exit(1)
            
    except Exception as e:
        QMessageBox.critical(None, "Ошибка подключения", 
            f"Не удалось подключиться к базе данных:\n\n{db_path}\n\nОшибка: {e}\n\n"
            "Убедитесь, что файл существует и не заблокирован.")
        sys.exit(1)
    
    # Сначала показываем окно авторизации
    login_win = LoginWindow()
    if login_win.exec_() == QDialog.Accepted:
        # После успешной авторизации открываем главное окно
        main_win = MainWindow()
        main_win.show()
        sys.exit(app.exec_())
    else:
        # Если авторизация отменена, закрываем приложение
        sys.exit(0)
