import os
import sys

import cv2
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import QMainWindow, QApplication
from ui.window_ui import Ui_MainWindow
from QTool.QTools import send_data
from yolov5 import YOLOv5, video_detect_generator



class MainWindow(QMainWindow, Ui_MainWindow):

    def __init__(self, parent=None, *args, **kwargs):
        super(MainWindow, self).__init__(parent, *args, **kwargs)
        self.setupUi(self)
        # self.setWindowTitle('')
        self.setAttribute(Qt.WA_StyledBackground, True)  # 激活背景
        self.yolo = YOLOv5()
        self.pt_list = os.listdir('./weights')
        print('print(self.pt_list)', self.pt_list)
        self.pt_list = [file for file in self.pt_list if file.endswith('.pt')]
        self.pt_list.sort(key=lambda x: os.path.getsize('./weights/' + x))
        self.comboBox_pt.clear()
        self.comboBox_pt.addItems(self.pt_list)

        self.is_stop = False
        print(self.pt_list)
        self.setup_ui()

    def setup_ui(self):
        """
        自定义信号与槽函数
        :return:
        """
        self.pushButton_stop.clicked.connect(self.stop_camera)
        # self.pushButton.clicked.connect(self.open_file)
        # self.pushButton_2.clicked.connect(self.select_pt)
        # self.pushButton_3.clicked.connect(self.open_file)
        # self.pushButton_4.clicked.connect(self.open_file)
        # self.pushButton_5.clicked.connect(self.open_file)
        # self.qtimer_search = QTimer(self)
        # self.qtimer_search.timeout.connect(lambda: self.search_pt())
        # self.qtimer_search.start(2000)

    def search_pt(self):
        pt_list = os.listdir('./weights')
        pt_list = [file for file in pt_list if file.endswith('.pt')]
        pt_list.sort(key=lambda x: os.path.getsize('./weights/' + x))

        if pt_list != self.pt_list:
            self.pt_list = pt_list
            self.comboBox_pt.clear()
            self.comboBox_pt.addItems(self.pt_list)

    def open_file(self):
        """open_file"""
        print('open_file')

    def select_pt(self):
        """select_pt"""
        pt_file = self.comboBox_pt.currentText()
        print('select_pt', pt_file)
        if pt_file != '':
            self.yolo._argmuent(os.path.join('weights', pt_file))

    def open_video(self):
        """open_video"""
        print('open_video')

    def open_camera(self):
        """open_camera"""
        print('open_camera')
        # show_result(self.yolo, 0)
        self.is_stop = False
        index = 0
        video_generator = video_detect_generator(self.yolo, index, '0.mp4')
        count = 0
        while True:
            result = next(video_generator)
            print(result['frame_copy'].shape, count)
            count += 1
            self.disp_img(self.label_left, result['frame_copy'])
            self.disp_img(self.label_right, result['frame'])
            print('xyxys',
                  result['xyxys'],
                  result['confs'],
                  result['cls_ids'],
                  result['class_counts']
                  )
            date_list = result['xyxys']
            for date in date_list:
                x1, y1, x2, y2 = date[0], date[1], date[2], date[3]
                print('x1,y1,x2,y2:', x1, y1, x2, y2)
                send_data()
            conf = ['{:.2f}'.format(confs) for confs in result['confs']]
            text = f"坐标： {result['xyxys']}，置信度：{conf}，数量：{len(result['cls_ids'])}，类别：{result['class_counts']}"
            if len(result['cls_ids']) > 0:
                self.display_text(text)
            # cv2.imshow('frame_copy', result['frame_copy'])
            # cv2.imshow('frame', result['frame'])
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            if self.is_stop:
                break
        video_generator.close()

    def stop_camera(self):
        """stop_camera"""
        print('stop_camera')
        self.is_stop = True
        # self.pushButton_stop

    def disp_img(self, label, image):
        # self.label_display.clear()
        image = cv2.resize(image, (380, 240))  # 设定图像尺寸为显示界面大小
        show = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        showImage = QImage(show.data, show.shape[1], show.shape[0], QImage.Format_RGB888)
        a = QPixmap.fromImage(showImage)
        label.setPixmap(a)
        # label.setScaledContents(True)
        # QApplication.processEvents()

    def display_text(self, text):
        """display_text"""
        self.textBrowser.append(text)


if __name__ == '__main__':
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()
    # window.showMaximized()    # 窗口最大化
    sys.exit(app.exec_())
