import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtWidgets import QToolBar, QToolButton

from MainWindow import MainWindow


if __name__ == '__main__':
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()
    # window.showMaximized()    # 窗口最大化
    sys.exit(app.exec_())
