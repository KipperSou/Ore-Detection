import os
import sys

import cv2
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import QMainWindow, QApplication, QTableWidgetItem

from QTool.QThreadTool import VIDEOThread
from ui.windows_ui import Ui_MainWindow
from yolov5 import YOLOv5


class MainWidows(QMainWindow, Ui_MainWindow):

    def __init__(self, parent=None, *args, **kwargs):
        super(MainWidows, self).__init__(parent, *args, **kwargs)
        self.setupUi(self)
        self.setAttribute(Qt.WA_StyledBackground, True)    # 激活背景
        self.setWindowFlags(Qt.FramelessWindowHint)    # 无边框
        self.h = self.height()
        self.w = self.width()
        self.window_point = None
        self.start_point = None
        self.yolo = YOLOv5()
        self.pt_list = os.listdir('./weights')
        print('print(self.pt_list)', self.pt_list)
        self.pt_list = [file for file in self.pt_list if file.endswith('.pt')]
        self.pt_list.sort(key=lambda x: os.path.getsize('./weights/' + x))
        # self.comboBox_pt.clear()
        # self.comboBox_pt.addItems(self.pt_list)
        self.is_stop = False
        self.setup_ui()

    """重写移动事件，不需要改变这里面的东西"""

    def mousePressEvent(self, e):
        self.start_point = e.globalPos()
        self.window_point = self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if self.start_point is not None:
            height = self.height()
            width = self.width()
            old_size = (self.h, self.w)
            new_size = (height, width)
            if new_size == old_size:
                self.ismoving = True
                relpos = e.globalPos() - self.start_point
                self.move(self.window_point + relpos)
            else:
                self.h = height
                self.w = width

    def mouseReleaseEvent(self, e):
        self.ismoving = False

    def setup_ui(self):
        self.select_pt()
        self.pushButton.clicked.connect(self.close)
        self.detect_thread = VIDEOThread()
        #self.detect_thread.disp_thread_signal.connect(self.open_camera)
        self.detect_thread.start()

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
        # pt_file = self.comboBox_pt.currentText()
        pt_file = "best.pt"
        print('select_pt', pt_file)
        if pt_file != '':
            self.yolo._argmuent(os.path.join('weights', pt_file))

    def open_video(self):
        """open_video"""
        print('open_video')

    # def open_camera(self):
    #     """open_camera"""
    #     print('open_camera')
    #     # show_result(self.yolo, 0)
    #     self.is_stop = False
    #     index = 0
    #     video_generator = video_detect_generator(self.yolo, index, '0.mp4')
    #     count = 0
    #     while True:
    #         result = next(video_generator)
    #         print(result['frame_copy'].shape, count)
    #         count += 1
    #         # self.disp_img(self.label, result['frame_copy'])
    #         self.disp_img(self.label, result['frame'])
    #         # print('xyxys',
    #         #       result['xyxys'],
    #         #       result['confs'],
    #         #       result['cls_ids'],
    #         #       result['class_counts']
    #         #       )
    #         data = result['xyxys']
    #         print('xyxys', data, type(data))
    #         # if data:
    #         #     x1, y1, x2, y2 = data[0], data[1], data[2], data[3]
    #
    #             # print('x1,y1,x2,y2:', type(x1), type(y1), type(x2), y2)
    #         self.add_table_Info(result)
    #         if data:
    #             for date in data:
    #                 x1, y1, x2, y2 = date[0], date[1], date[2], date[3]
    #
    #                 print('x1,y1,x2,y2:', type(x1),  type(y1),  type(x2), y2)
    #                 # send_data()
    #         conf = ['{:.2f}'.format(confs) for confs in result['confs']]
    #         text = f"坐标： {result['xyxys']}，置信度：{conf}，数量：{len(result['cls_ids'])}，类别：{result['class_counts']}"
    #         if len(result['cls_ids']) > 0:
    #             self.display_text(text)
    #         # cv2.imshow('frame_copy', result['frame_copy'])
    #         # cv2.imshow('frame', result['frame'])
    #         if cv2.waitKey(1) & 0xFF == ord('q'):
    #             break
    #         if self.is_stop:
    #             break
    #     video_generator.close()

    def stop_camera(self):
        """stop_camera"""
        self.is_stop = True

    def disp_img(self, label, image):
        # self.label_display.clear()
        image = cv2.resize(image, (640, 480))  # 设定图像尺寸为显示界面大小
        show = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        showImage = QImage(show.data, show.shape[1], show.shape[0], QImage.Format_RGB888)
        a = QPixmap.fromImage(showImage)
        label.setPixmap(a)
        # label.setScaledContents(True)
        # QApplication.processEvents()

    def add_table_Info(self, result):
        """
        表格添加数据
        :param info: 信息列表
        :return:
        """
        xyxys = result['xyxys'],
        confs = result['confs'],
        cls_ids = result['cls_ids'],
        class_counts = result['class_counts']    # {'ore': 3}

        # tab:数据填充到表中
        # infoCount = len(info)
        # # tab:设置行数
        # self.tableWidget.setRowCount(infoCount)
        for i, v in enumerate(xyxys):
            for j, c in enumerate(v):
                if i == 0:
                    print('12', i, j, list(class_counts.keys()))
                item = QTableWidgetItem(str(c))
                item.setTextAlignment(Qt.AlignHCenter | Qt.AlignVCenter)
                self.tableWidget.setItem(i, j, item)

    def display_text(self, text):
        """display_text"""
        # self.textBrowser.append(text)
        print('display_text', text)

    def closeEvent(self, event):
        """closeEvent"""
        super().closeEvent(event)
        self.stop_camera()


if __name__ == '__main__':
    app = QApplication(sys.argv)

    window = MainWidows()
    window.show()

    sys.exit(app.exec_())

