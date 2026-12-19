import os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QFileDialog,
    QLabel, QPushButton, QListWidget,
    QHBoxLayout, QVBoxLayout
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from PIL import Image, ImageFilter

# Создание окна приложения
app = QApplication([])
win = QWidget()
win.resize(800, 550)
win.setWindowTitle('Редактор изображений')

# --- Создание виджетов по схеме ---
btn_dir = QPushButton('Папка')
lw_files = QListWidget()

lb_image = QLabel('Картинка')
lb_image.setAlignment(Qt.AlignCenter)

btn_left = QPushButton('Лево')
btn_right = QPushButton('Право')
btn_flip = QPushButton('Зеркало')
btn_sharp = QPushButton('Резкость')
btn_bw = QPushButton('Ч/Б')

# --- Сборка макета (Layout) ---
row = QHBoxLayout()          # Основная горизонтальная линия
col1 = QVBoxLayout()         # Левая колонка (Папка + список файлов)
col2 = QVBoxLayout()         # Правая колонка (Картинка + кнопки)

col1.addWidget(btn_dir)
col1.addWidget(lw_files)

row_tools = QHBoxLayout()    # Нижний ряд кнопок
row_tools.addWidget(btn_left)
row_tools.addWidget(btn_right)
row_tools.addWidget(btn_flip)
row_tools.addWidget(btn_sharp)
row_tools.addWidget(btn_bw)

col2.addWidget(lb_image, 95)
col2.addLayout(row_tools)

# Соотношение ширины левой и правой колонок (25% на 75%)
row.addLayout(col1, 25)
row.addLayout(col2, 75)
win.setLayout(row)

# --- Логика работы с папкой и файлами ---
workdir = ''

def filter_files(files, extensions):
    result = []
    for filename in files:
        for ext in extensions:
            if filename.lower().endswith(ext):
                result.append(filename)
    return result

def choose_workdir():
    global workdir
    workdir = QFileDialog.getExistingDirectory()

def show_filenames_list():
    extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp']
    choose_workdir()
    if workdir:
        filenames = filter_files(os.listdir(workdir), extensions)
        lw_files.clear()
        lw_files.addItems(filenames)

btn_dir.clicked.connect(show_filenames_list)

# --- Класс для обработки изображений ---
class ImageProcessor:
    def __init__(self):
        self.image = None
        self.dir = None
        self.filename = None
        self.save_dir = 'Modified/'

    def load_image(self, dir_path, filename):
        self.dir = dir_path
        self.filename = filename
        image_path = os.path.join(dir_path, filename)
        self.image = Image.open(image_path)

    def save_image(self):
        path = os.path.join(self.dir, self.save_dir)
        if not os.path.exists(path):
            os.mkdir(path)
        image_path = os.path.join(path, self.filename)
        self.image.save(image_path)

    def show_image(self, path):
        lb_image.hide()
        pixmapimage = QPixmap(path)
        w, h = lb_image.width(), lb_image.height()
        pixmapimage = pixmapimage.scaled(w, h, Qt.KeepAspectRatio)
        lb_image.setPixmap(pixmapimage)
        lb_image.show()

    def do_bw(self):
        if self.image:
            self.image = self.image.convert('L')
            self.save_image()
            self.show_image(os.path.join(self.dir, self.save_dir, self.filename))

    def do_left(self):
        if self.image:
            self.image = self.image.transpose(Image.ROTATE_90)
            self.save_image()
            self.show_image(os.path.join(self.dir, self.save_dir, self.filename))

    def do_right(self):
        if self.image:
            self.image = self.image.transpose(Image.ROTATE_270)
            self.save_image()
            self.show_image(os.path.join(self.dir, self.save_dir, self.filename))

    def do_flip(self):
        if self.image:
            self.image = self.image.transpose(Image.FLIP_LEFT_RIGHT)
            self.save_image()
            self.show_image(os.path.join(self.dir, self.save_dir, self.filename))

    def do_sharpen(self):
        if self.image:
            self.image = self.image.filter(ImageFilter.SHARPEN)
            self.save_image()
            self.show_image(os.path.join(self.dir, self.save_dir, self.filename))

workimage = ImageProcessor()

def show_chosen_image():
    if lw_files.currentRow() >= 0:
        filename = lw_files.currentItem().text()
        workimage.load_image(workdir, filename)
        image_path = os.path.join(workimage.dir, workimage.filename)
        workimage.show_image(image_path)

# --- Привязка событий к кнопкам и списку ---
lw_files.currentRowChanged.connect(show_chosen_image)

btn_bw.clicked.connect(workimage.do_bw)
btn_left.clicked.connect(workimage.do_left)
btn_right.clicked.connect(workimage.do_right)
btn_flip.clicked.connect(workimage.do_flip)
btn_sharp.clicked.connect(workimage.do_sharpen)

win.show()
app.exec()