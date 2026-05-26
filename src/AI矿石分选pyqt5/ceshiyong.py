# -*- coding: utf-8 -*-
import threading
import time
from datetime import datetime

from QTool.QTools import *
import datatoair
from datatoair import *
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from PIL.ImageQt import align8to32
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QImage, QPixmap, qRgba
from PyQt5.QtWidgets import *
from ultralytics import YOLO
import asyncio
from CamOperation_class import CameraOperation
from MvImport.MvCameraControl_class import *
from wind_0304 import MainWidows


def rgb(r, g, b, a=255):
    """(Internal) Turns an RGB color into a Qt compatible color integer."""
    # use qRgb to pack the colors, and then turn the resulting long
    # into a negative integer with the same bitpattern.
    return qRgba(r, g, b, a) & 0xFFFFFFFF


def _toqclass_helper(im):
    data = None
    colortable = None
    exclusive_fp = False

    # handle filename, if given instead of image name
    if hasattr(im, "toUtf8"):
        # FIXME - is this really the best way to do this?
        im = str(im.toUtf8(), "utf-8")
    qt_version = '5'
    qt_format = QImage.Format if qt_version == "6" else QImage
    if im.mode == "1":
        format = qt_format.Format_Mono
    elif im.mode == "L":
        format = qt_format.Format_Indexed8
        colortable = [rgb(i, i, i) for i in range(256)]
    elif im.mode == "P":
        format = qt_format.Format_Indexed8
        palette = im.getpalette()
        colortable = [rgb(*palette[i: i + 3]) for i in range(0, len(palette), 3)]
    elif im.mode == "RGB":
        # Populate the 4th channel with 255
        im = im.convert("RGBA")

        data = im.tobytes("raw", "BGRA")
        format = qt_format.Format_RGB32
    elif im.mode == "RGBA":
        data = im.tobytes("raw", "BGRA")
        format = qt_format.Format_ARGB32
    elif im.mode == "I;16":
        im = im.point(lambda i: i * 256)

        format = qt_format.Format_Grayscale16
    else:
        if exclusive_fp:
            im.close()
        msg = f"unsupported image mode {repr(im.mode)}"
        raise ValueError(msg)

    size = im.size
    __data = data or align8to32(im.tobytes(), size[0], im.mode)
    if exclusive_fp:
        im.close()
    return {"data": __data, "size": size, "format": format, "colortable": colortable}


class ImageQt5(QImage):
    def __init__(self, im):
        """
        An PIL image wrapper for Qt.  This is a subclass of PyQt's QImage
        class.

        :param im: A PIL Image object, or a file name (given either as
            Python string or a PyQt string object).
        """
        im_data = _toqclass_helper(im)
        # must keep a reference, or Qt will crash!
        # All QImage constructors that take data operate on an existing
        # buffer, so this buffer has to hang on for the life of the image.
        # Fixes https://github.com/python-pillow/Pillow/issues/1370
        self.__data = im_data["data"]
        super().__init__(
            self.__data,
            im_data["size"][0],
            im_data["size"][1],
            im_data["format"],
        )
        if im_data["colortable"]:
            self.setColorTable(im_data["colortable"])


class CameraOP:
    def __init__(self, main_window: MainWidows):
        self.main_window = main_window
        self.deviceList = MV_CC_DEVICE_INFO_LIST()
        print(self.deviceList)
        self.sera = None
        self.cam = MvCamera()
        self.sera = open_uart("COM4", 115200)
        # self.sera = serial.Serial("COM4", dsrdtr=True)
        self.nSelCamIndex = 0

        self.obj_cam_operation = 0

        self.isOpen = False
        self.buf_save_image = None
        self.buf_lock = threading.Lock()

        self.isCalibMode = True
        self.open_device()
        self.main_window.pushButton_3.clicked.connect(self.close_device)
        self.isGrabbing = False
        self.stop_event = threading.Event()
        self.send_count =0;
        self.current_thread = None
        self.last_result_string = None
        self.lock = threading.Lock()  # 用于线程安全地更新last_result_string


    def set_v8_model(self, model):
        self.v8 = YOLO(model)

    def perdict(self, img):
        startall = time.time()
        start = time.time()
        results = self.v8(img)

        end = time.time()
        shijiancha = end - start
        print("识别延迟时间" + str(int(shijiancha * 1000)) + "ms")

        r = []
        fasong_values = []
        for result in results:
            boxes = result.boxes
            print("result:")
            for box in boxes:
                ids = int(box.cls.cpu().numpy()[0])
                name = result.names[ids]
                xyxy = box.xyxy.cpu().numpy()[0]
                conf = round(box.conf.cpu().numpy()[0], 3)
                print('name: ', name, ' xyxy: ', xyxy, ' id: ', ids, ' conf: ', conf)
                x1 = int(xyxy[0] / 64)
                x2 = int(xyxy[2] / 64)
                if x1>32 :x1=32
                if x2>32: x2=32

                if x1!=None and x2!=None and name == "N":
                # if 2>1:
                #     fasong = datatoair.zym_to_air1(1, 32, 32)
                    fasong = datatoair.zym_to_air1(x1,x2,32)
                    fasong_values.append(fasong)
                # self.send_count = 0;
                # self.stop_event.is_set()

                r.append((name, xyxy, ids, conf))

        if fasong_values:
            result_string = ''.join(fasong_values)

            with self.lock:
                if result_string != self.last_result_string:
                    self.last_result_string = result_string

                    if self.current_thread and self.current_thread.is_alive():
                        self.stop_event.set()
                        self.current_thread.join()
                        self.stop_event.clear()

                    self.current_thread = threading.Thread(target=self.send_serial_data, args=(result_string,x1,x2))
                    self.current_thread.start()


            endall = time.time()
            shijianchaall = endall - startall
            print("总延时时间" + str(int(shijianchaall * 1000)) + "ms")

        return r
    def send_serial_data(self, result_string,x1,x2):
        while not self.stop_event.is_set():

            start = time.time()
            send_data1(self.sera, result_string)
            end = time.time()
            shijiancha = end - start
            self.send_count+=1
            print("串口发送内容:" + str(result_string))
            print('计数：'+str(self.send_count))
            if self.send_count<=10:
             time.sleep(0.002)
            else:
             self.stop_event.set()
             self.send_count=0

            file_path = "D:/test0.txt"
            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
            with open(file_path, 'a', encoding='utf-8') as file:
             file.write(current_time + ':源数据:' + str(x1) + ':' + str(x2) + ',发送数据' + result_string + ';\n')
        # send_data1(self.sera,result_string)
        # file_path1 = "D:\yolov5_6_1_flask\mp3\kk.mp3"  # 请将文件路径替换为你的MP3文件路径
        # datatoair.play_music(file_path1,None)
        # pygame.mixer.music.stop()
        # 初始化pygame
        # pygame.init()
        # # 设置音频模式
        # pygame.mixer.init()
        # # 加载MP3文件
        # sound = pygame.mixer.Sound('D:\yolov5_6_1_flask\mp3\kk.mp3')
        # # 播放音频
        # sound.play()

        # def work_wre(num1, num2, num3):

    #     return datatoair.zym_to_air(x1=int(round(xyxy[0],2)), x2=int(round(xyxy[2],2)))
    # 此处识别# 到标签为N的数据执行函数.zym_to_air1（a，b,c)
    # ,a,b代表xyxy[0]和xyxy[2],
    # c暂时定义32，将函数返回值发送给 send_data(ore_tx_buf),参照0314单元里;
    def perdict_pic(self, pic_path):
        self.h_thread_handle = threading.Thread(target=self.perdict_pic_thread, daemon=True)
        self.pic_path = pic_path
        self.h_thread_handle.start()

    def perdict_pic_thread(self):
        image = Image.open(self.pic_path)
        r = self.perdict(image)
        res = {
            'xyxys': [],
            'confs': [],
            'cls_ids': [],
            'class_counts': [],
        }
        classcount = [0, 0]
        for (name, xyxy, ids, conf) in r:
            draw = ImageDraw.Draw(image)
            top = (xyxy[0], xyxy[1])
            bot = (xyxy[2], xyxy[3])
            font = ImageFont.truetype("arial.ttf", 20)
            draw.text((xyxy[0], xyxy[1]), name, font=font)
            classcount[int(ids)] += 1
            if name == 'N':
                draw.rectangle([top, bot], width=4, outline='red')
            elif name == 'Y':
                draw.rectangle([top, bot], width=4, outline='green')
        self.set_table_info(r, classcount)

        qimage = ImageQt5(image)
        # qimage = QImage(bgr_image.data, self.st_frame_info.nWidth, self.st_frame_info.nHeight, self.st_frame_info.nWidth * 3, QImage.Format_RGB888)
        qpixmap = QPixmap.fromImage(qimage)
        width = 640
        height = 480
        qpixmap = qpixmap.scaled(width, height,
                                 aspectRatioMode=Qt.AspectRatioMode.KeepAspectRatio,
                                 transformMode=Qt.TransformationMode.SmoothTransformation)

        self.main_window.disp_img(self.main_window.label, qpixmap)

    def perdict_video(self, video_path):
        self.h_thread_handle = threading.Thread(target=self.perdict_video_thread, daemon=True)
        self.video_path = video_path
        self.h_thread_handle.start()

    def perdict_video_thread(self):

        cap = cv2.VideoCapture(self.video_path)

        if not cap.isOpened():
            print('error open video')
            return
        while True:
            ret, frame = cap.read()
            if ret:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = Image.fromarray(frame_rgb)
                r = self.perdict(image)

                res = {
                    'xyxys': [],
                    'confs': [],
                    'cls_ids': [],
                    'class_counts': [],
                }
                classcount = [0, 0]
                for (name, xyxy, ids, conf) in r:
                    draw = ImageDraw.Draw(image)
                    top = (xyxy[0], xyxy[1])
                    bot = (xyxy[2], xyxy[3])
                    font = ImageFont.truetype("arial.ttf", 20)
                    draw.text((xyxy[0], xyxy[1]), name, font=font)
                    classcount[int(ids)] += 1

                    if name == 'N':
                        draw.rectangle([top, bot], width=4, outline='red')

                    elif name == 'Y':
                        draw.rectangle([top, bot], width=4, outline='green')
                self.set_table_info(r, classcount)

                qimage = ImageQt5(image)
                # qimage = QImage(bgr_image.data, self.st_frame_info.nWidth, self.st_frame_info.nHeight, self.st_frame_info.nWidth * 3, QImage.Format_RGB888)
                qpixmap = QPixmap.fromImage(qimage)
                width = 640
                height = 480
                qpixmap = qpixmap.scaled(width, height,
                                         aspectRatioMode=Qt.AspectRatioMode.KeepAspectRatio,
                                         transformMode=Qt.TransformationMode.SmoothTransformation)

                self.main_window.disp_img(self.main_window.label, qpixmap)
                cv2.waitKey(10)
                # (10)这个值可以调小看效果

            else:
                break
        cap.release()

    def set_table_info(self, res, counts):
        count = self.main_window.tableWidget.rowCount()
        for _ in range(count):
            self.main_window.tableWidget.removeRow(0)
        for (name, xyxy, ids, conf) in res:
            row_pos = self.main_window.tableWidget.rowCount()
            self.main_window.tableWidget.insertRow(row_pos)
            self.main_window.tableWidget.setItem(row_pos, 0, QTableWidgetItem(str(name)))
            self.main_window.tableWidget.setItem(row_pos, 1, QTableWidgetItem(str(round(xyxy[0], 2))))
            self.main_window.tableWidget.setItem(row_pos, 2, QTableWidgetItem(str(round(xyxy[1], 2))))
            self.main_window.tableWidget.setItem(row_pos, 3, QTableWidgetItem(str(round(xyxy[2], 2))))
            self.main_window.tableWidget.setItem(row_pos, 4, QTableWidgetItem(str(round(xyxy[3], 2))))
            self.main_window.tableWidget.setItem(row_pos, 5, QTableWidgetItem(str(conf)))
            self.main_window.tableWidget.setItem(row_pos, 6, QTableWidgetItem(str(counts[int(ids)])))
            # datatoair.zym_to_air(1,100)

    def open_device(self):
        self.deviceList = MV_CC_DEVICE_INFO_LIST()
        ret = MvCamera.MV_CC_EnumDevices(MV_GIGE_DEVICE | MV_USB_DEVICE, self.deviceList)
        if ret != 0:
            print('no device')
            sys.exit(-1)
        self.obj_cam_operation = CameraOperation(self.cam, self.deviceList, self.nSelCamIndex)
        ret = self.obj_cam_operation.Open_device()
        if 0 != ret:
            print('Open device failed ret')
            self.isOpen = False
            sys.exit(-1)
        else:
            self.obj_cam_operation.Set_trigger_mode(False)
            self.isOpen = True

    def get_frame_and_set(self):
        self.start_grabbing()
        self.b_exit = False
        self.h_thread_handle = threading.Thread(target=self.work_thread, daemon=True)
        self.h_thread_handle.start()

    def close_device(self):
        self.b_exit = True
        self.stop_grabbing()
        if self.isOpen:
            self.obj_cam_operation.Close_device()
            self.isOpen = False

    def start_grabbing(self):
        ret = self.obj_cam_operation.obj_cam.MV_CC_StartGrabbing()
        if ret != 0:
            print("Start grabbing failed ret------------------------------")
        else:
            self.isGrabbing = True

    # ch:停止取流 | en:Stop grab image
    def stop_grabbing(self):

        ret = self.obj_cam_operation.Stop_grabbing()
        if ret != 0:
            print("Stop grabbing failed ret:")
        else:
            self.isGrabbing = False

    def work_thread(self):
        stOutFrame = MV_FRAME_OUT()
        memset(byref(stOutFrame), 0, sizeof(stOutFrame))

        while True:
            ret = self.obj_cam_operation.obj_cam.MV_CC_GetImageBuffer(stOutFrame, 1000)
            if 0 == ret:
                # 拷贝图像和图像信息
                if self.buf_save_image is None:
                    self.buf_save_image = (c_ubyte * stOutFrame.stFrameInfo.nFrameLen)()
                self.st_frame_info = stOutFrame.stFrameInfo

                # 获取缓存锁
                self.buf_lock.acquire()
                cdll.msvcrt.memcpy(byref(self.buf_save_image), stOutFrame.pBufAddr, self.st_frame_info.nFrameLen)
                self.buf_lock.release()

                #print("get one frame: Width[%d], Height[%d], nFrameNum[%d]"
                #      % (self.st_frame_info.nWidth, self.st_frame_info.nHeight, self.st_frame_info.nFrameNum))
                # 释放缓存
                self.obj_cam_operation.obj_cam.MV_CC_FreeImageBuffer(stOutFrame)
            else:
                print("no data")
                continue

            # 从内存拷贝的帧格式为BayerRG8
            image_array = np.frombuffer(self.buf_save_image, dtype=np.uint8).reshape(self.st_frame_info.nHeight,
                                                                                     self.st_frame_info.nWidth, -1)
            print(image_array.shape)

            bgr_image = image_array
            # rgb_image = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2RGB)

            image = Image.fromarray(bgr_image)
            r = self.perdict(image)
            res = {
                'xyxys': [],
                'confs': [],
                'cls_ids': [],
                'class_counts': [],
            }
            classcount = [0, 0]
            for (name, xyxy, ids, conf) in r:
                draw = ImageDraw.Draw(image)
                top = (xyxy[0], xyxy[1])
                bot = (xyxy[2], xyxy[3])
                font = ImageFont.truetype("arial.ttf", 20)
                draw.text((xyxy[0], xyxy[1]), name, font=font)
                classcount[int(ids)] += 1
                if name == 'N':
                    draw.rectangle([top, bot], width=2, outline='red')
                elif name == 'Y':
                    draw.rectangle([top, bot], width=2, outline='blue')
            self.set_table_info(r, classcount)

            qimage = ImageQt5(image)
            #qimage = QImage(bgr_image.data, self.st_frame_info.nWidth, self.st_frame_info.nHeight, self.st_frame_info.nWidth * 3, QImage.Format_RGB888)
            qpixmap = QPixmap.fromImage(qimage)
            width = 640
            height = 480
            qpixmap = qpixmap.scaled(width, height,
                                     aspectRatioMode=Qt.AspectRatioMode.KeepAspectRatio,
                                     transformMode=Qt.TransformationMode.SmoothTransformation)

            self.main_window.disp_img(self.main_window.label, qpixmap)

            # 是否退出
            if self.b_exit:
                if self.buf_save_image is not None:
                    del self.buf_save_image
                break


if __name__ == "__main__":
    # def set_continue_mode():
    #     strError = None
    #
    #     ret = obj_cam_operation.Set_trigger_mode(False)
    #     if ret != 0:
    #         print(Set continue mode failed)
    #     else:
    #         ui.radioContinueMode.setChecked(True)
    #         ui.radioTriggerMode.setChecked(False)
    #         ui.bnSoftwareTrigger.setEnabled(False)
    #
    # # ch:设置软触发模式 | en:set software trigger mode
    # def set_software_trigger_mode():
    #
    #     ret = obj_cam_operation.Set_trigger_mode(True)
    #     if ret != 0:
    #         strError = "Set trigger mode failed ret:" + ToHexStr(ret)
    #         QMessageBox.warning(mainWindow, "Error", strError, QMessageBox.Ok)
    #     else:
    #         ui.radioContinueMode.setChecked(False)
    #         ui.radioTriggerMode.setChecked(True)
    #         ui.bnSoftwareTrigger.setEnabled(isGrabbing)
    #
    # # ch:设置触发命令 | en:set trigger software
    # def trigger_once():
    #     ret = obj_cam_operation.Trigger_once()
    #     if ret != 0:
    #         strError = "TriggerSoftware failed ret:" + ToHexStr(ret)
    #         QMessageBox.warning(mainWindow, "Error", strError, QMessageBox.Ok)
    #
    # # ch:存图 | en:save image
    # def save_bmp():
    #     ret = obj_cam_operation.Save_Bmp()
    #     if ret != MV_OK:
    #         strError = "Save BMP failed ret:" + ToHexStr(ret)
    #         QMessageBox.warning(mainWindow, "Error", strError, QMessageBox.Ok)
    #     else:
    #         print("Save image success")
    #
    # def is_float(str):
    #     try:
    #         float(str)
    #         return True
    #     except ValueError:
    #         return False
    #
    #
    # # ch: 获取参数 | en:get param
    # def get_param():
    #     ret = obj_cam_operation.Get_parameter()
    #     if ret != MV_OK:
    #         strError = "Get param failed ret:" + ToHexStr(ret)
    #         QMessageBox.warning(mainWindow, "Error", strError, QMessageBox.Ok)
    #     else:
    #         ui.edtExposureTime.setText("{0:.2f}".format(obj_cam_operation.exposure_time))
    #         ui.edtGain.setText("{0:.2f}".format(obj_cam_operation.gain))
    #         ui.edtFrameRate.setText("{0:.2f}".format(obj_cam_operation.frame_rate))
    #
    # # ch: 设置参数 | en:set param
    # def set_param():
    #     frame_rate = ui.edtFrameRate.text()
    #     exposure = ui.edtExposureTime.text()
    #     gain = ui.edtGain.text()
    #
    #     if is_float(frame_rate)!=True or is_float(exposure)!=True or is_float(gain)!=True:
    #         strError = "Set param failed ret:" + ToHexStr(MV_E_PARAMETER)
    #         QMessageBox.warning(mainWindow, "Error", strError, QMessageBox.Ok)
    #         return MV_E_PARAMETER
    #
    #     ret = obj_cam_operation.Set_parameter(frame_rate, exposure, gain)
    #     if ret != MV_OK:
    #         strError = "Set param failed ret:" + ToHexStr(ret)
    #         QMessageBox.warning(mainWindow, "Error", strError, QMessageBox.Ok)
    #
    #     return MV_OK
    #
    # # ch: 设置控件状态 | en:set enable status
    #
    #
    # # ch: 初始化app, 绑定控件与函数 | en: Init app, bind ui and api
    # app = QApplication(sys.argv)
    # mainWindow = QMainWindow()
    # ui = Ui_MainWindow()
    # ui.setupUi(mainWindow)
    # ui.bnEnum.clicked.connect(enum_devices)
    # ui.bnOpen.clicked.connect(open_device)
    # ui.bnClose.clicked.connect(close_device)
    # ui.bnStart.clicked.connect(start_grabbing)
    # ui.bnStop.clicked.connect(stop_grabbing)
    #
    # ui.bnSoftwareTrigger.clicked.connect(trigger_once)
    # ui.radioTriggerMode.clicked.connect(set_software_trigger_mode)
    # ui.radioContinueMode.clicked.connect(set_continue_mode)
    #
    # ui.bnGetParam.clicked.connect(get_param)
    # ui.bnSetParam.clicked.connect(set_param)
    #
    # ui.bnSaveImage.clicked.connect(save_bmp)
    #
    # mainWindow.show()
    #
    # app.exec_()
    #
    # close_device()
    #
    # sys.exit()

    MvCamera.MV_CC_Initialize()
    app = QApplication(sys.argv)

    window = MainWidows()
    # global RUNNING
    # RUNNING = True
    op = CameraOP(window)
    op.set_v8_model('D:\\best.pt')

    window.show()
    # 15 B4  16:B8

    #读取摄像头   1
    op.get_frame_and_set()
    #读取视频    2
    # op.perdict_video('D:\\矿石视频\\Video_0719.avi')
    # 读取图片   3
    # op.perdict_pic('C:\\Users\\Administrator\\Desktop\\Image_20240712085711171.jpg')
    # op.perdict_pic('D:\\test_jpg\\Image_2N.jpg')
    # window.showMaximized()    # 窗口最大化
    sys.exit(app.exec_())
    MvCamera.MV_CC_Finalize()
    op.close_device()
