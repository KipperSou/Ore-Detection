import os
import sys
import time

import cv2
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import QMainWindow, QApplication, QTableWidgetItem, QHeaderView
from QTool.QTools import recv_data, get_dict_value, find_num_mix_list
from QTool.QThreadTool import VIDEOThread
from QTool.QTools import send_data
from datatoair import find_min
from ui.windows_ui import Ui_MainWindow
from ui.setsys import SetSyswin
from yolov5 import video_detect_generator, YOLOv5
# import datatoair
# print(datatoair.zym_to_air(1, 2))


class MainWidows(QMainWindow, Ui_MainWindow):

    def __init__(self, parent=None, *args, **kwargs):
        super(MainWidows, self).__init__(parent, *args, **kwargs)
        self.setupUi(self)
        self.setAttribute(Qt.WA_StyledBackground, True)    # 激活背景
        self.setWindowFlags(Qt.FramelessWindowHint)    # 无边框
        self.tableWidget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.set_sys_win = SetSyswin()
        self.set_sys_win.set_data_all_signal.connect(self.set_all_values)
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
        timer = QTimer(self)
        timer.timeout.connect(self.display_time)
        self.pushButton.clicked.connect(self.close)
        self.pushButton_2.clicked.connect(self.show_set_window)
        self.pushButton_3.clicked.connect(self.stop_camera)
        self.detect_thread = VIDEOThread()
        self.detect_thread.disp_thread_signal.connect(self.open_camera)
        timer.start()
        self.detect_thread.start()

    def display_time(self):
        """display_time"""
        text = time.strftime('系统时间：%Y{}%m{}%d{}%H{}%M{}%S{}\t', time.localtime()).format('年', '月', '日', '时', '分', '秒')
        self.label_time.setText(text)

    def show_set_window(self):
        """show_set_window"""
        self.stop_camera()
        self.stop_camera()
        self.set_sys_win.display()

    def search_pt(self):
        pt_list = os.listdir('./weights')
        pt_list = [file for file in pt_list if file.endswith('.pt')]
        pt_list.sort(key=lambda x: os.path.getsize('./weights/' + x))

        if pt_list != self.pt_list:
            self.pt_list = pt_list
            self.comboBox_pt.clear()
            self.comboBox_pt.addItems(self.pt_list)

    def set_all_values(self, data):
        """set_all_values"""
        print('set_all_values', data)
        self.yolo._argmuent(data['set_value'])


    def open_file(self):
        """open_file"""
        print('open_file')

    def select_pt(self):
        """select_pt"""
        # pt_file = self.comboBox_pt.currentText()
        data = recv_data()
        pt_file = "best.pt"
        if data != {}:
            'set_value'
            self.yolo._argmuent(data['set_value'])
        else:
            data['model_pt'] = os.path.join('weights', pt_file)
            self.yolo._argmuent(data)

    def open_video(self):
        """open_video"""
        print('open_video')

    def open_camera(self):
        """open_camera"""
        json_data = recv_data()
        self.is_stop = False
        index = 0
        # width = json_data['set_value']['width']
        # height = json_data['set_value']['height']

        width = get_dict_value("width")
        height = get_dict_value("height")
        class_name = get_dict_value("class_name")
        type_name = get_dict_value("type_name")
        video_generator = video_detect_generator(self.yolo, index, '0.mp4', width, height)
        count = 0
        while True:
            result = next(video_generator)
            # print("open_camera", result)
            count += 1
            # self.disp_img(self.label, result['frame_copy'])
            self.disp_img(self.label, result['frame'])
            # print('xyxys',
            #       result['xyxys'],
            #       result['confs'],
            #       result['cls_ids'],
            #       result['class_counts']
            #       )
            cls_names = result['class_counts']
            data = result['xyxys']
            # print('xyxys', data, result)
            # if data:
            #     x1, y1, x2, y2 = data[0], data[1], data[2], data[3]

                # print('x1,y1,x2,y2:', type(x1), type(y1), type(x2), y2)

            self.add_table_Info(result)
            if data:
                y1_data = []
                y2_data = []
                ore_txbufs = []
                waste_txbufs = []
                for date in data:
                    x1, y1, x2, y2 = date[0], date[1], date[2], date[3]
                    import datatoair
                    # txbuf = datatoair.zym_to_air1(x1=21, x2=189, x3=640)
                    # print("class_name", cls_names, type(cls_names))

                    y1_data.append(y1)
                    y2_data.append(y2)

                    # result_min = find_min(y2,3333,4333)
                    # print("最小值：", result_min)
                    if class_name in cls_names and class_name == 'ore':
                        # print('class_name', class_name)
                        if type_name == "宽度":
                            txbuf = datatoair.zym_to_air1(x1=int(x1), x2=int(x2), x3=width)
                            ore_txbufs.append(txbuf)
                        else:
                            txbuf = datatoair.zym_to_air1(x1=int(y1), x2=int(y2), x3=height)
                            ore_txbufs.append(txbuf)
                        # print('x1,y1,x2,y2:', txbuf)
                        # '889FA79FAFB78F9F'
                        # send_data(txbuf)
                    if class_name in cls_names and class_name == 'waste':
                        # print('8e')
                        if type_name == "宽度":
                            txbuf = datatoair.zym_to_air1(x1=int(x1), x2=int(x2), x3=width)
                            waste_txbufs.append(txbuf)
                        else:
                            txbuf = datatoair.zym_to_air1(x1=int(y1), x2=int(y2), x3=height)
                            waste_txbufs.append(txbuf)
                        # txbuf = "8E"
                        # send_data(txbuf)
                # print('y_data', y1_data, y2_data)
                # find_num_list(y_data, )
                # result_min1 = find_min(y1_data)
                result_min2 = find_min(y2_data)
                numbers_mix = find_num_mix_list(y1_data, result_min2)
                print("最小值：", y1_data, y2_data, numbers_mix, result_min2)

                ore_tx_buf = ''.join(ore_txbufs)
                if ore_tx_buf != '' and class_name == 'ore':
                    send_data(ore_tx_buf)
                    # print('ore_tx_buf', ore_tx_buf, ore_txbufs)
                    ore_txbufs = []
                    # print('ore_tx_buf', ore_tx_buf, ore_txbufs,'x1:',x1,'x2:',x2)
                waste_tx_buf = ''.join(waste_txbufs)
                if waste_tx_buf != '' and class_name == 'waste':
                    send_data(waste_tx_buf)
                    waste_txbufs = []
                    # print('waste_tx_buf', waste_tx_buf)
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
        self.is_stop = True

    def disp_img(self, label, image):
        """
        窗口尺寸
        :param label:
        :param image:
        :return:
        """
        data = recv_data()
        width = data['set_value']['width']
        height = data['set_value']['height']
        image = cv2.resize(image, (width, height))  # 设定图像尺寸为显示界面大小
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
        xyxys = result['xyxys']
        confs = result['confs']
        cls_ids = result['cls_ids']
        class_counts = result['class_counts']
        self.tableWidget.setRowCount(len(confs))
        for i, id in enumerate(cls_ids):
            # print('class_counts', list(class_counts.keys()), cls_ids)
            if id == 0:
                idname = list(class_counts.keys())[0]
            else:
                class_count_list = list(class_counts.keys())
                if len(class_count_list) > 1:
                    idname = list(class_counts.keys())[1]
                else:
                    idname = list(class_counts.keys())[0]
            item1 = self.item_text(str(idname))
            item2 = self.item_text(str(xyxys[i][0]))
            item3 = self.item_text(str(xyxys[i][1]))
            item4 = self.item_text(str(xyxys[i][2]))
            item5 = self.item_text(str(xyxys[i][3]))
            item6 = self.item_text(f"{confs[i]:.2f}")
            item7 = self.item_text(str(class_counts[idname]))
            self.tableWidget.setItem(i, 0, item1)
            self.tableWidget.setItem(i, 1, item2)
            self.tableWidget.setItem(i, 2, item3)
            self.tableWidget.setItem(i, 3, item4)
            self.tableWidget.setItem(i, 4, item5)
            self.tableWidget.setItem(i, 5, item6)
            self.tableWidget.setItem(i, 6, item7)

    def item_text(self, text):
        """item_text"""
        item = QTableWidgetItem(text)
        item.setTextAlignment(Qt.AlignHCenter | Qt.AlignVCenter)
        return item

    def display_text(self, text):
        """display_text"""
        # self.textBrowser.append(text)
        # print('display_text', text)

    def closeEvent(self, event):
        """closeEvent"""
        super().closeEvent(event)
        self.stop_camera()


if __name__ == '__main__':
    app = QApplication(sys.argv)

    window = MainWidows()
    window.show()
    # window.showMaximized()    # 窗口最大化
    sys.exit(app.exec_())
