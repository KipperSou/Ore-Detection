import os
import sys
import time
import cv2
from PyQt5.QtCore import Qt, QTimer, QUrl, pyqtSignal
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
from PyQt5.QtWidgets import QMainWindow, QApplication, QTableWidgetItem, QHeaderView
#from IKapCGrabContinuous import main_rtmp, stop
from QTool.QTools import recv_data, get_dict_value
from QTool.QThreadTool import VIDEOThread
#from QTool.QTools import uart_send_data
#from QTool.QTools import send_data
from ultralytics import YOLO
from ui.windows import Ui_MainWindow
from ui.setsys import SetSyswin
from yolov5 import video_detect_generator, YOLOv5, detect_generator_frame
import datatoair
# print(datatoair.zym_to_air(1, 2))


class MainWidows(QMainWindow, Ui_MainWindow):
    # image_signal = pyqtSignal(numpy.ndarray)
    image_signal = pyqtSignal(dict)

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
        self.yolo = YOLO("yolov8.yaml").load("weights/yolov8n.pt")
        self.pt_list = os.listdir('./weights')
        # print('print(self.pt_list)', self.pt_list)
        self.pt_list = [file for file in self.pt_list if file.endswith('.pt')]
        self.pt_list.sort(key=lambda x: os.path.getsize('./weights/' + x))
        # self.comboBox_pt.clear()
        # self.comboBox_pt.addItems(self.pt_list)
        self.is_stop = False

        # path = get_path_directory()
        # self.audio_file = path.parent.joinpath('mp3', 'kk.wav')
        # self.media_player = QMediaPlayer(None, QMediaPlayer.StreamPlayback)
        # # self.media_player.stateChanged.connect(self.audio_play)
        # self.set_audio_file_name()

        # self.audio_play_start = True
        # self.audio_player_thread = AudioPlayer()
        # self.audio_player_thread._argument(self.audio_file)
        # self.audio_player_thread.play_finished_signal.connect(self.audio_play_finished)

        self.setup_ui()

    """重写移动事件，不需要改变这里面的东西"""

    def closeEvent(self, event):
        # 停止所有后台线程
        if hasattr(self, 'camera_op') and self.camera_op:
            self.camera_op.b_exit = True
        event.accept()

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
        self.image_signal.connect(self.start_rtmp)
        self.select_pt()
        timer = QTimer(self)
        timer.timeout.connect(self.display_time)
        self.pushButton.clicked.connect(self.close)
        self.pushButton_2.clicked.connect(self.show_set_window)
        self.pushButton_3.clicked.connect(self.stop_camera)
        self.detect_thread = VIDEOThread()
        self.detect_thread.disp_thread_signal.connect(self.open_camera)
        self.detect_thread.play_audio_start_signal.connect(self.audio_play_finished)
        timer.start()
        self.detect_thread.start()



    def audio_play_finished(self, stated):
        """audio_play_finished"""
        self.audio_play_start = True
        print('audio_play_finished', stated, self.media_player.state())
        # self.media_player.play()
        self.audio_play()

    def audio_player_stated(self, stated):
        """audio_player_stated"""
        print('audio_player_stated', stated)
        if stated == QMediaPlayer.StoppedState:
            print('QMediaPlayer', stated)
            self.audio_play()


    def set_audio_file_name(self):
        """audio_pley_start"""
        url = QUrl.fromLocalFile(str(self.audio_file))
        content = QMediaContent(url)
        self.media_player.setMedia(content)
        # self.media_player.stateChanged.connect(self.audio_player_stated)

    def audio_play(self):
        """audio_play_start"""
        if self.media_player.state() == QMediaPlayer.PlayingState:
            self.media_player.stop()
            print('QMediaPlayer stop')
        self.media_player.play()
        print('QMediaPlayer play')


    def display_time(self):
        """display_time"""
        text = time.strftime('系统时间：%Y{}%m{}%d{}%H{}%M{}%S{}\t', time.localtime()).format('年', '月', '日', '时', '分', '秒')
        self.label_time.setText(text)

    def show_set_window(self):
        """show_set_window"""
        self.stop_camera()
        # self.stop_camera()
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
             # 如果数据包含 'set_value'，更新模型参数
            if "set_value" in data:
                self.yolo.args["set_value"] = data['set_value']
            else:
                raise KeyError("'set_value' key is missing in the received data.")
        else:
            # 如果数据为空，加载默认权重文件
            data['model_pt'] = os.path.join('weights', pt_file)
            self.yolo = YOLO(data['model_pt'])

    def open_video(self):
        """open_video"""
        print('open_video')

    def open_camera2(self):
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
            cls_ids = result['cls_ids']
            ore_data = []
            waste_data = []
            for i, cls_id in enumerate(cls_ids):
                if cls_id == 0:
                    ore_data.append(data[i])
                else:
                    waste_data.append(data[i])
            # print('xyxys', data, ore_data, waste_data)   0305
            # if data:
            #     x1, y1, x2, y2 = data[0], data[1], data[2], data[3]

                # print('x1,y1,x2,y2:', type(x1), type(y1), type(x2), y2)

            self.add_table_Info(result)
            if data:
                ore_txbufs = []
                waste_txbufs = []


                ore_y1_data = [y1_data_list[1] for y1_data_list in ore_data]
                # y2_min = min(y2_data)
                if ore_y1_data:
                    ore_y1_max = max(ore_y1_data)
                    # y2_min = 260
                    # data_list = [data_list for data_list in datas if data_list[1] > y2_min]
                    ore_data_list = [data_list for data_list in ore_data if (640 - data_list[3]) < ore_y1_max]
                    if class_name in cls_names and class_name == 'ore':
                        for date in ore_data_list:
                            x1, y1, x2, y2 = date[0], date[1], date[2], date[3]
                            # if class_name in cls_names and class_name == 'ore':
                            print('class_name', class_name)
                            if type_name == "宽度":
                                txbuf = datatoair.zym_to_air1(x1=int(x1), x2=int(x2), x3=width)
                                ore_txbufs.append(txbuf)
                            else:
                                txbuf = datatoair.zym_to_air1(x1=int(y1), x2=int(y2), x3=height)
                                ore_txbufs.append(txbuf)

                    ore_tx_buf = ''.join(ore_txbufs)
                    if ore_tx_buf != '' and class_name == 'ore':
                        send_data(ore_tx_buf)
                        print('ore_tx_buf', ore_data_list, ore_tx_buf, ore_txbufs, '\nore发音', self.audio_play_start)

                        # 发送ore数据时发语音
                        # if self.audio_play_start:
                        #     self.audio_play_start = False
                        #     self.audio_player_msg()
                        self.detect_thread.play_audio_start_signal.emit(True)
                        ore_txbufs = []
                        # print('ore_tx_buf', ore_tx_buf, ore_txbufs,'x1:',x1,'x2:',x2)

                waste_y1_data = [y1_data_list[1] for y1_data_list in waste_data]
                if waste_y1_data:
                    # y2_min = min(y2_data)
                    waste_y1_max = max(waste_y1_data)
                    # y2_min = 260
                    # data_list = [data_list for data_list in datas if data_list[1] > y2_min]
                    waste_data_list = [data_list for data_list in waste_data if (640 - data_list[3]) < waste_y1_max]


                    if class_name in cls_names and class_name == 'waste':
                        for date in waste_data_list:
                            x1, y1, x2, y2 = date[0], date[1], date[2], date[3]
                            # print('8e')
                            if type_name == "宽度":
                                txbuf = datatoair.zym_to_air1(x1=int(x1), x2=int(x2), x3=width)
                                waste_txbufs.append(txbuf)
                            else:
                                txbuf = datatoair.zym_to_air1(x1=int(y1), x2=int(y2), x3=height)
                                waste_txbufs.append(txbuf)
                            # txbuf = "8E"
                            # send_data(txbuf)

                    waste_tx_buf = ''.join(waste_txbufs)
                    if waste_tx_buf != '' and class_name == 'waste':
                        send_data(waste_tx_buf)
                        waste_txbufs = []
                        print('waste_tx_buf', waste_data_list, waste_txbufs, waste_tx_buf, '\nwaste发音', self.audio_play_start)
                        self.detect_thread.play_audio_start_signal.emit(True)
                        # 0528
                        # 发送waste数据时发语音
                        # if self.audio_play_start:
                        #     self.audio_player_msg()
                #     if __name__ == "__main__":
                #         file_path = "C:\Users\xcy_its\Desktop\20240126\yolov5-6.1-flask\yolov5-6.1-flaskl\mp3\kk.mp3"  # 请将文件路径替换为你的MP3文件路径
                #         datatoair.play_music(file_path)
                #         # input("Press Enter to stop playback...")
                #         pygame.mixer.music.stop()
                # # =====================================================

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

    def open_camera(self):
        """open_camera"""
        # main_rtmp(self.image_signal)
        ...

    def start_rtmp(self, result):
        print('opencv', type(result))
        self.disp_img(self.label, result['frame'])


    def show_data(self):
        json_data = recv_data()
        self.is_stop = False
        self.is_start = True
        index = 0
        # width = json_data['set_value']['width']
        # height = json_data['set_value']['height']

        width = get_dict_value("width")
        height = get_dict_value("height")
        class_name = get_dict_value("class_name")
        type_name = get_dict_value("type_name")
        # video_generator = video_detect_generator(self.yolo, index, '0.mp4', width, height)
        # model, ret, frame, video_name, width, height, fps=0
        video_generator = detect_generator_frame(self.yolo, self.is_start, frame, '0.mp4', width, height, 0)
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
            cls_ids = result['cls_ids']
            ore_data = []
            waste_data = []
            for i, cls_id in enumerate(cls_ids):
                if cls_id == 0:
                    ore_data.append(data[i])
                else:
                    waste_data.append(data[i])
            # print('xyxys', data, ore_data, waste_data)   0305
            # if data:
            #     x1, y1, x2, y2 = data[0], data[1], data[2], data[3]

                # print('x1,y1,x2,y2:', type(x1), type(y1), type(x2), y2)

            self.add_table_Info(result)
            if data:
                ore_txbufs = []
                waste_txbufs = []


                ore_y1_data = [y1_data_list[1] for y1_data_list in ore_data]
                # y2_min = min(y2_data)
                if ore_y1_data:
                    ore_y1_max = max(ore_y1_data)
                    # y2_min = 260
                    # data_list = [data_list for data_list in datas if data_list[1] > y2_min]
                    ore_data_list = [data_list for data_list in ore_data if (640 - data_list[3]) < ore_y1_max]
                    if class_name in cls_names and class_name == 'ore':
                        for date in ore_data_list:
                            x1, y1, x2, y2 = date[0], date[1], date[2], date[3]
                            # if class_name in cls_names and class_name == 'ore':
                            print('class_name', class_name)
                            if type_name == "宽度":
                                txbuf = datatoair.zym_to_air1(x1=int(x1), x2=int(x2), x3=width)
                                ore_txbufs.append(txbuf)
                            else:
                                txbuf = datatoair.zym_to_air1(x1=int(y1), x2=int(y2), x3=height)
                                ore_txbufs.append(txbuf)

                    ore_tx_buf = ''.join(ore_txbufs)
                    if ore_tx_buf != '' and class_name == 'ore':
                        send_data(ore_tx_buf)
                        print('ore_tx_buf', ore_data_list, ore_tx_buf, ore_txbufs, '\nore发音', self.audio_play_start)

                        # 发送ore数据时发语音
                        # if self.audio_play_start:
                        #     self.audio_play_start = False
                        #     self.audio_player_msg()
                        self.detect_thread.play_audio_start_signal.emit(True)
                        ore_txbufs = []
                        # print('ore_tx_buf', ore_tx_buf, ore_txbufs,'x1:',x1,'x2:',x2)

                waste_y1_data = [y1_data_list[1] for y1_data_list in waste_data]
                if waste_y1_data:
                    # y2_min = min(y2_data)
                    waste_y1_max = max(waste_y1_data)
                    # y2_min = 260
                    # data_list = [data_list for data_list in datas if data_list[1] > y2_min]
                    waste_data_list = [data_list for data_list in waste_data if (640 - data_list[3]) < waste_y1_max]


                    if class_name in cls_names and class_name == 'waste':
                        for date in waste_data_list:
                            x1, y1, x2, y2 = date[0], date[1], date[2], date[3]
                            # print('8e')
                            if type_name == "宽度":
                                txbuf = datatoair.zym_to_air1(x1=int(x1), x2=int(x2), x3=width)
                                waste_txbufs.append(txbuf)
                            else:
                                txbuf = datatoair.zym_to_air1(x1=int(y1), x2=int(y2), x3=height)
                                waste_txbufs.append(txbuf)
                            # txbuf = "8E"
                            # send_data(txbuf)

                    waste_tx_buf = ''.join(waste_txbufs)
                    if waste_tx_buf != '' and class_name == 'waste':
                        send_data(waste_tx_buf)
                        waste_txbufs = []
                        print('waste_tx_buf', waste_data_list, waste_txbufs, waste_tx_buf, '\nwaste发音', self.audio_play_start)
                        self.detect_thread.play_audio_start_signal.emit(True)
                        # 0528
                        # 发送waste数据时发语音
                        # if self.audio_play_start:
                        #     self.audio_player_msg()
                #     if __name__ == "__main__":
                #         file_path = "C:\Users\xcy_its\Desktop\20240126\yolov5-6.1-flask\yolov5-6.1-flaskl\mp3\kk.mp3"  # 请将文件路径替换为你的MP3文件路径
                #         datatoair.play_music(file_path)
                #         # input("Press Enter to stop playback...")
                #         pygame.mixer.music.stop()
                # # =====================================================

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

    def start_rtmp2(self, frame):
        print('opencv', type(frame))
        json_data = recv_data()
        self.is_stop = False
        self.is_start = True
        index = 0
        # width = json_data['set_value']['width']
        # height = json_data['set_value']['height']

        width = get_dict_value("width")
        height = get_dict_value("height")
        class_name = get_dict_value("class_name")
        type_name = get_dict_value("type_name")
        # video_generator = video_detect_generator(self.yolo, index, '0.mp4', width, height)
        # model, ret, frame, video_name, width, height, fps=0
        video_generator = detect_generator_frame(self.yolo, self.is_start, frame, '0.mp4', width, height, 0)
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
            cls_ids = result['cls_ids']
            ore_data = []
            waste_data = []
            for i, cls_id in enumerate(cls_ids):
                if cls_id == 0:
                    ore_data.append(data[i])
                else:
                    waste_data.append(data[i])
            # print('xyxys', data, ore_data, waste_data)   0305
            # if data:
            #     x1, y1, x2, y2 = data[0], data[1], data[2], data[3]

                # print('x1,y1,x2,y2:', type(x1), type(y1), type(x2), y2)

            self.add_table_Info(result)
            if data:
                ore_txbufs = []
                waste_txbufs = []


                ore_y1_data = [y1_data_list[1] for y1_data_list in ore_data]
                # y2_min = min(y2_data)
                if ore_y1_data:
                    ore_y1_max = max(ore_y1_data)
                    # y2_min = 260
                    # data_list = [data_list for data_list in datas if data_list[1] > y2_min]
                    ore_data_list = [data_list for data_list in ore_data if (640 - data_list[3]) < ore_y1_max]
                    if class_name in cls_names and class_name == 'ore':
                        for date in ore_data_list:
                            x1, y1, x2, y2 = date[0], date[1], date[2], date[3]
                            # if class_name in cls_names and class_name == 'ore':
                            print('class_name', class_name)
                            if type_name == "宽度":
                                txbuf = datatoair.zym_to_air1(x1=int(x1), x2=int(x2), x3=width)
                                ore_txbufs.append(txbuf)
                            else:
                                txbuf = datatoair.zym_to_air1(x1=int(y1), x2=int(y2), x3=height)
                                ore_txbufs.append(txbuf)

                    ore_tx_buf = ''.join(ore_txbufs)
                    if ore_tx_buf != '' and class_name == 'ore':
                        send_data(ore_tx_buf)
                        print('ore_tx_buf', ore_data_list, ore_tx_buf, ore_txbufs, '\nore发音', self.audio_play_start)

                        # 发送ore数据时发语音
                        # if self.audio_play_start:
                        #     self.audio_play_start = False
                        #     self.audio_player_msg()
                        self.detect_thread.play_audio_start_signal.emit(True)
                        ore_txbufs = []
                        # print('ore_tx_buf', ore_tx_buf, ore_txbufs,'x1:',x1,'x2:',x2)

                waste_y1_data = [y1_data_list[1] for y1_data_list in waste_data]
                if waste_y1_data:
                    # y2_min = min(y2_data)
                    waste_y1_max = max(waste_y1_data)
                    # y2_min = 260
                    # data_list = [data_list for data_list in datas if data_list[1] > y2_min]
                    waste_data_list = [data_list for data_list in waste_data if (640 - data_list[3]) < waste_y1_max]


                    if class_name in cls_names and class_name == 'waste':
                        for date in waste_data_list:
                            x1, y1, x2, y2 = date[0], date[1], date[2], date[3]
                            # print('8e')
                            if type_name == "宽度":
                                txbuf = datatoair.zym_to_air1(x1=int(x1), x2=int(x2), x3=width)
                                waste_txbufs.append(txbuf)
                            else:
                                txbuf = datatoair.zym_to_air1(x1=int(y1), x2=int(y2), x3=height)
                                waste_txbufs.append(txbuf)
                            # txbuf = "8E"
                            # send_data(txbuf)

                    waste_tx_buf = ''.join(waste_txbufs)
                    if waste_tx_buf != '' and class_name == 'waste':
                        send_data(waste_tx_buf)
                        waste_txbufs = []
                        print('waste_tx_buf', waste_data_list, waste_txbufs, waste_tx_buf, '\nwaste发音', self.audio_play_start)
                        self.detect_thread.play_audio_start_signal.emit(True)
                        # 0528
                        # 发送waste数据时发语音
                        # if self.audio_play_start:
                        #     self.audio_player_msg()
                #     if __name__ == "__main__":
                #         file_path = "C:\Users\xcy_its\Desktop\20240126\yolov5-6.1-flask\yolov5-6.1-flaskl\mp3\kk.mp3"  # 请将文件路径替换为你的MP3文件路径
                #         datatoair.play_music(file_path)
                #         # input("Press Enter to stop playback...")
                #         pygame.mixer.music.stop()
                # # =====================================================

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
        # stop()
        self.is_stop = True

    def disp_img(self, label, image):
        """
        窗口尺寸
        :param label:
        :param image:
        :return:
        """
        # data = recv_data()
        # width = data['set_value']['width']
        # height = data['set_value']['height']
        # print(width, height)
        # width = 640
        # height = int(480 / (4096 /640))
        # image = cv2.resize(image, (width, height))  # 设定图像尺寸为显示界面大小
        # show = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        # showImage = QImage(show.data, show.shape[1], show.shape[0], QImage.Format_RGB888)
        # a = QPixmap.fromImage(image)
        label.setPixmap(image)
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
    #window.set_v8_model(r'D:\Letgo\Code\CV\AI矿石分选pyqt5\weights\best.pt')
    window.show()
    #window.perdict_video('D:\\矿石视频\\Video_0719.avi')
    sys.exit(app.exec_())
