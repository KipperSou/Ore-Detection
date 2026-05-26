import os
import sys
from PyQt5.QtCore import QCoreApplication, Qt, pyqtSignal
from PyQt5.QtWidgets import QDialog, QApplication

from QTool.QTools import write_set_values, get_available_serial_ports, get_model_pt, get_dict_item, get_dict_value
from ui.setsys_ui import Ui_Dialog


class SetSyswin(QDialog, Ui_Dialog):
    set_data_all_signal = pyqtSignal(dict)

    def __init__(self, parent=None, *args, **kwargs):
        super(SetSyswin, self).__init__(parent, *args, **kwargs)
        self.setupUi(self)
        self.setAttribute(Qt.WA_StyledBackground, True)  # 激活背景
        self.setWindowModality(Qt.ApplicationModal)
        self.setup_ui()

    def setup_ui(self):
        self.get_com()
        self.add_items(self.comboBox_pt, get_model_pt())
        self.set_default_values()
        self.pushButton_ok.clicked.connect(self.save_set_values)
        self.pushButton_cancel.clicked.connect(self.close)

    def set_default_values(self):
        """
        "model_pt": "best.pt",
        "type_name": "\u9ad8\u5ea6",
        "class_name": "ore",
        "com_port": "COM5",
        "fps": 30,
        "value": 0,
        "times": 0,
        "size": 1,
        "width": 640,
        "hight": 480,
        "iou": 0.25,
        "conf": 0.45
        :return:
        """
        model_pt = get_dict_value("model_pt")
        type_name = get_dict_value("type_name")
        class_name = get_dict_value("class_name")
        com_port = get_dict_value("com_port")
        fps = get_dict_value("fps")
        value = get_dict_value("value")
        times = get_dict_value("times")
        size = get_dict_value("size")
        width = get_dict_value("width")
        height = get_dict_value("height")
        iou = get_dict_value("iou")
        conf = get_dict_value("conf")
        self.set_comboBox_current_index(self.comboBox_pt, model_pt)
        self.set_comboBox_current_index(self.comboBox_type, type_name)
        self.set_comboBox_current_index(self.comboBox_class, class_name)
        self.doubleSpinBox_iou.setProperty("value", iou)
        self.doubleSpinBox_conf.setProperty("value", conf)
        self.spinBox_value.setProperty("value", value)
        self.spinBox_times.setProperty("value", times)
        self.spinBox_size.setProperty("value", size)
        self.spinBox_width.setProperty("value", width)
        self.spinBox_height.setProperty("value", height)
        self.spinBox_fps.setProperty("value", fps)

    def set_comboBox_current_index(self, comboBox, text):
        """
        设置默认值
        :param comboBox:
        :param text:
        :return:
        """
        index = comboBox.findText(text)
        if index != -1:
            comboBox.setCurrentIndex(index)
        else:
            comboBox.setCurrentIndex(0)

    def get_set_values(self):
        """
        获取所有参数
        """
        model_pt = self.comboBox_pt.currentText()
        type_name = self.comboBox_type.currentText()
        class_name = self.comboBox_class.currentText()
        com_port = self.comboBox_com.currentText()
        fps = self.spinBox_fps.value()
        value = self.spinBox_value.value()
        times = self.spinBox_times.value()
        size = self.spinBox_size.value()
        width = self.spinBox_width.value()
        height = self.spinBox_height.value()
        iou_num = self.doubleSpinBox_iou.value()
        conf_num = self.doubleSpinBox_conf.value()
        iou = get_dict_item(iou_num)
        conf = get_dict_item(conf_num)
        data_values = {"set_value": {
            'model_pt': model_pt,
            "type_name": type_name,
            "class_name": class_name,
            "com_port": com_port,
            "fps": fps,
            "value": value,
            "times": times,
            "size": size,
            "width": width,
            "height": height,
            "iou": iou,
            "conf": conf,
        }
        }
        return data_values

    def add_items(self, comboBox, items, item=None):
        """add_items"""
        comboBox.clear()
        comboBox.addItems(items)
        if item is not None:
            comboBox.setCurrentIndex(items.index(item))
        else:
            comboBox.setCurrentIndex(0)

    def get_com(self):
        """get_com"""
        port_list = get_available_serial_ports()
        self.add_items(self.comboBox_com, port_list)

    def save_set_values(self):
        """save_set_values"""
        data_values = self.get_set_values()
        write_set_values(data_values)
        self.set_data_all_signal.emit(data_values)

    def display(self):
        """display"""
        self.show()


if __name__ == '__main__':
    app = QApplication(sys.argv)

    window = SetSyswin()
    window.show()
    # window.showMaximized()    # 窗口最大化
    sys.exit(app.exec_())
