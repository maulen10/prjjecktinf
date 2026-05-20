import sys
import json
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, 
    QHBoxLayout, QLineEdit, QPushButton, QListWidget, 
    QListWidgetItem, QComboBox, QLabel, QMessageBox, QInputDialog
)
from PyQt5.QtCore import Qt

# Имя файла для хранения данных
DATA_FILE = "tasks.json"

class TaskFlowApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TaskFlow — Менеджер задач")
        self.resize(600, 450)
        
        # Внутреннее хранилище задач (список словарей)
        self.tasks = []
        
        # Загрузка данных перед созданием интерфейса
        self.load_tasks()
        
        # Инициализация интерфейса
        self.init_ui()
        
        # Первичное отображение задач
        self.update_task_list()

    def init_ui(self):
        # Главный виджет и основной вертикальный layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)

        # --- 1. ВЕРХНЯЯ ПАНЕЛЬ (Поиск и Добавление) ---
        top_layout = QVBoxLayout()
        
        # Строка поиска
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск задач...")
        self.search_input.textChanged.connect(self.update_task_list)
        top_layout.addWidget(self.search_input)
        
        # Поле ввода + кнопка добавить
        add_task_layout = QHBoxLayout()
        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("Введите название новой задачи...")
        self.task_input.returnPressed.connect(self.add_task) # Добавление по Enter
        
        self.add_btn = QPushButton("Добавить задачу")
        self.add_btn.clicked.connect(self.add_task)
        
        add_task_layout.addWidget(self.task_input)
        add_task_layout.addWidget(self.add_btn)
        top_layout.addLayout(add_task_layout)
        
        main_layout.addLayout(top_layout)

        # --- 2. ЦЕНТРАЛЬНАЯ ЧАСТЬ (Список и Управление) ---
        center_layout = QHBoxLayout()
        
        # Список задач
        self.task_list_widget = QListWidget()
        center_layout.addWidget(self.task_list_widget, stretch=4) # Занимает больше места
        
        # Правая панель кнопок
        right_panel_layout = QVBoxLayout()
        
        self.status_btn = QPushButton("Выполнено")
        self.status_btn.clicked.connect(self.toggle_task_status)
        
        self.edit_btn = QPushButton("Редактировать")
        self.edit_btn.clicked.connect(self.edit_task)
        
        self.delete_btn = QPushButton("Удалить")
        self.delete_btn.clicked.connect(self.delete_task)
        
        # Стилизация кнопки удаления для наглядности
        self.delete_btn.setStyleSheet("QPushButton { color: red; }")
        
        right_panel_layout.addWidget(self.status_btn)
        right_panel_layout.addWidget(self.edit_btn)
        right_panel_layout.addWidget(self.delete_btn)
        right_panel_layout.addStretch() # Прижимает кнопки к верху панели
        
        center_layout.addLayout(right_panel_layout, stretch=1)
        main_layout.addLayout(center_layout)

        # --- 3. НИЖНЯЯ ПАНЕЛЬ (Фильтры и статистика) ---
        bottom_layout = QHBoxLayout()
        
        self.filter_combobox = QComboBox()
        self.filter_combobox.addItems(["Все задачи", "Только выполненные", "Только невыполненные"])
        self.filter_combobox.currentIndexChanged.connect(self.update_task_list)
        
        self.stats_label = QLabel("Всего задач: 0")
        
        bottom_layout.addWidget(self.filter_combobox)
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.stats_label)
        
        main_layout.addLayout(bottom_layout)

    # --- ЛОГИКА ПРИЛОЖЕНИЯ ---

    def load_tasks(self):
        """Загрузка списка задач из JSON файла."""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.tasks = json.load(f)
            except json.JSONDecodeError:
                self.tasks = []
        else:
            self.tasks = []

    def save_tasks(self):
        """Сохранение текущего списка задач в JSON файл."""
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=4)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить данные: {e}")

    def update_task_list(self):
        """Обновление QListWidget с учетом фильтра и поиска."""
        self.task_list_widget.clear()
        
        search_text = self.search_input.text().lower()
        filter_index = self.filter_combobox.currentIndex()
        
        total_counter = 0

        for index, task in enumerate(self.tasks):
            title = task["title"]
            is_done = task["done"]
            
            # Логика поиска
            if search_text and search_text not in title.lower():
                continue
                
            # Логика фильтрации
            # 0: Все, 1: Только выполненные, 2: Только невыполненные
            if filter_index == 1 and not is_done:
                continue
            if filter_index == 2 and is_done:
                continue
                
            # Формирование отображаемого текста
            status_marker = "[✓] " if is_done else "[ ] "
            item_text = f"{status_marker} {title}"
            
            # Создание элемента списка
            item = QListWidgetItem(item_text)
            # Привязываем реальный индекс задачи из self.tasks к элементу интерфейса
            item.setData(Qt.UserRole, index) 
            
            # Небольшое визуальное различие для выполненных задач
            if is_done:
                item.setForeground(Qt.gray)
                
            self.task_list_widget.addItem(item)
            total_counter += 1
            
        # Обновление счетчика на нижней панели
        self.stats_label.setText(f"Отображено задач: {total_counter} (из {len(self.tasks)})")

    def add_task(self):
        """Добавление новой задачи."""
        title = self.task_input.text().strip()
        if not title:
            QMessageBox.warning(self, "Предупреждение", "Название задачи не может быть пустым!")
            return
            
        new_task = {"title": title, "done": False}
        self.tasks.append(new_task)
        
        self.task_input.clear()
        self.save_tasks()
        self.update_task_list()

    def get_selected_task_index(self):
        """Вспомогательный метод для получения индекса выбранной задачи."""
        selected_item = self.task_list_widget.currentItem()
        if not selected_item:
            QMessageBox.warning(self, "Предупреждение", "Пожалуйста, выберите задачу из списка.")
            return None
        return selected_item.data(Qt.UserRole)

    def toggle_task_status(self):
        """Переключение статуса задачи (выполнено/не выполнено)."""
        task_index = self.get_selected_task_index()
        if task_index is not None:
            self.tasks[task_index]["done"] = not self.tasks[task_index]["done"]
            self.save_tasks()
            self.update_task_list()

    def edit_task(self):
        """Редактирование текста задачи."""
        task_index = self.get_selected_task_index()
        if task_index is not None:
            current_title = self.tasks[task_index]["title"]
            
            # Вызов стандартного диалогового окна ввода текста
            new_title, ok = QInputDialog.getText(
                self, "Редактирование", "Измените название задачи:", QLineEdit.Normal, current_title
            )
            
            if ok and new_title.strip():
                self.tasks[task_index]["title"] = new_title.strip()
                self.save_tasks()
                self.update_task_list()
            elif ok:
                QMessageBox.warning(self, "Предупреждение", "Название задачи не может быть пустым!")

    def delete_task(self):
        """Удаление задачи."""
        task_index = self.get_selected_task_index()
        if task_index is not None:
            # Подтверждение удаления
            reply = QMessageBox.question(
                self, "Удаление", "Вы уверены, что хотите удалить эту задачу?",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                self.tasks.pop(task_index)
                self.save_tasks()
                self.update_task_list()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TaskFlowApp()
    window.show()
    sys.exit(app.exec_())