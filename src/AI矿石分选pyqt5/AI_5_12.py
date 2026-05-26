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
from PyQt5.QtWidgets import QApplication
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


def print_ok():
    # print('OK')

    # 创建一个新的定时器，10毫秒后再次调用print_ok
    threading.Timer(0.010, print_ok).start()


def print_ok1(self=None):
    send_data1(self.sera, '9FAC')
    threading.Timer(0.010, print_ok1).start()
    pass


class CameraOP:
    def __init__(self, main_window):
        self.main_window = main_window
        self.model = None
        self.cap = None
        self.isGrabbing = False
        self.b_exit = False

    def set_v8_model(self, model_path):
        """加载YOLOv8模型"""
        self.v8 = YOLO(model_path)

    def perdict(self, img):
        """执行YOLO预测并返回结果列表"""
        results = self.v8(img)
        r = []
        for result in results:
            boxes = result.boxes
            for box in boxes:
                ids: int = int(box.cls.cpu().numpy()[0])
                name = result.names[ids]
                xyxy = box.xyxy.cpu().numpy()[0].astype(int)
                conf = round(float(box.conf.cpu().numpy()[0]), 3)
                r.append((name, xyxy, ids, conf))
        return r

    def set_table_info(self, res, counts):
        """在表格中显示检测结果"""
        count = self.main_window.tableWidget.rowCount()
        for _ in range(count):
            self.main_window.tableWidget.removeRow(0)
        for (name, xyxy, ids, conf) in res:
            row_pos = self.main_window.tableWidget.rowCount()
            self.main_window.tableWidget.insertRow(row_pos)
            self.main_window.tableWidget.setItem(row_pos, 0, QTableWidgetItem(str(name)))
            self.main_window.tableWidget.setItem(row_pos, 1, QTableWidgetItem(str(xyxy[0])))
            self.main_window.tableWidget.setItem(row_pos, 2, QTableWidgetItem(str(xyxy[1])))
            self.main_window.tableWidget.setItem(row_pos, 3, QTableWidgetItem(str(xyxy[2])))
            self.main_window.tableWidget.setItem(row_pos, 4, QTableWidgetItem(str(xyxy[3])))
            self.main_window.tableWidget.setItem(row_pos, 5, QTableWidgetItem(str(conf)))
            self.main_window.tableWidget.setItem(row_pos, 6, QTableWidgetItem(str(counts[int(ids)])))

    def perdict_video(self, video_path):
        """从本地视频文件开始推理"""
        if not os.path.exists(video_path):
            print("视频文件不存在")
            return
        self.cap = cv2.VideoCapture(video_path)
        if not self.cap.isOpened():
            print("无法打开视频文件")
            return

        self.isGrabbing = True
        self.h_thread_handle = threading.Thread(target=self.work_thread, daemon=True)
        self.h_thread_handle.start()

    def work_thread(self):
        while self.isGrabbing and not self.b_exit:
            ret, frame = self.cap.read()
            if not ret:
                print("视频播放结束或出错")
                break

            # 转换为PIL图像用于YOLO推理
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = Image.fromarray(frame_rgb)

            # 执行预测
            r = self.perdict(image)

            # 绘制检测框和文字
            draw = ImageDraw.Draw(image)
            font = ImageFont.truetype("arial.ttf", 20)
            classcount = [0, 0]
            for (name, xyxy, ids, conf) in r:
                top = (xyxy[0], xyxy[1])
                bot = (xyxy[2], xyxy[3])
                draw.text(top, name, font=font, fill="red")
                draw.rectangle([top, bot], width=2, outline='blue')
                classcount[int(ids)] += 1

            # 更新表格
            self.set_table_info(r, classcount)

            # 显示图像
            qimage = self.pil2pixmap(image)
            qpixmap = qimage.scaled(960, 400,
                                    aspectRatioMode=Qt.AspectRatioMode.KeepAspectRatio,
                                    transformMode=Qt.TransformationMode.SmoothTransformation)
            self.main_window.disp_img(self.main_window.label, qpixmap)

            # 控制帧率
            time.sleep(0.03)

        self.release_video()

    def release_video(self):
        """释放资源"""
        if self.cap and self.cap.isOpened():
            self.cap.release()
        self.isGrabbing = False

    def pil2pixmap(self, im):
        """PIL图像转QPixmap"""
        data = im.tobytes("raw", "RGB")
        qim = QImage(data, im.size[0], im.size[1], QImage.Format_RGB888)
        pix = QPixmap.fromImage(qim)
        return pix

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
    #     frame_rate = ui.edxposureTime.text()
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

    app = QApplication([])
    window = MainWidows()
    op = CameraOP(window)

    # 加载YOLO模型
    model_path = r'D:\Letgo\Code\CV\AI矿石分选pyqt5\weights\best.pt'
    op.set_v8_model(model_path)

    # 设置窗口显示
    window.show()

    # 播放指定视频（支持 .avi 格式）
    video_path = 'D:\\Letgo\\Code\\CV\AI矿石分选pyqt5\\Video_0719.avi'  # 替换为你自己的视频路径
    op.perdict_video(video_path)

    app.exec_()

