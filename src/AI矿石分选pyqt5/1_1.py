import os
import sys
import time
import cv2
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import (QMainWindow, QApplication, QTableWidgetItem,
                             QHeaderView, QFileDialog)
from ultralytics import YOLO  # YOLOv8模型


class VideoThread(QThread):
    frame_signal = pyqtSignal(dict)
    fps_signal = pyqtSignal(float)

    def __init__(self):
        super().__init__()
        self.model = None
        self.cap = None
        self.running = False
        self.source = 0  # 默认摄像头
        self.fps = 0

    def setup(self, model_path, source):
        # 加载YOLOv8模型
        self.model = YOLO(model_path)
        self.source = source
        self.running = True

    def run(self):
        self.cap = cv2.VideoCapture(self.source)
        prev_time = 0

        while self.running and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                break

            # 计算FPS
            current_time = time.time()
            self.fps = 1 / (current_time - prev_time)
            prev_time = current_time

            # YOLOv8推理
            results = self.model(frame)

            # 解析结果
            result_data = {
                'frame': frame,
                'detections': [],
                'fps': self.fps
            }

            for result in results:
                boxes = result.boxes
                for box in boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    conf = float(box.conf[0])
                    cls_id = int(box.cls[0])
                    cls_name = self.model.names[cls_id]

                    result_data['detections'].append({
                        'bbox': (x1, y1, x2, y2),
                        'confidence': conf,
                        'class': cls_name
                    })

            self.frame_signal.emit(result_data)
            self.fps_signal.emit(self.fps)

        self.cap.release()

    def stop(self):
        self.running = False
        self.wait()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.init_ui()
        self.init_model()

        # 视频处理线程
        self.video_thread = VideoThread()
        self.video_thread.frame_signal.connect(self.update_frame)
        self.video_thread.fps_signal.connect(self.update_fps)

        # 初始化统计信息
        self.detection_counts = {}

    def init_ui(self):
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.tableWidget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # 连接按钮事件
        self.btn_camera.clicked.connect(self.open_camera)
        self.btn_file.clicked.connect(self.open_file)
        self.btn_stop.clicked.connect(self.stop_detection)

    def init_model(self):
        # 加载YOLOv8模型
        model_path = os.path.join('weights', 'yolov8.pt')
        if not os.path.exists(model_path):
            raise FileNotFoundError("YOLOv8模型文件未找到")
        self.model = YOLO(model_path)

    def open_camera(self):
        self.video_thread.setup(self.model, 0)
        self.video_thread.start()
        self.lbl_status.setText("摄像头模式")

    def open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择视频文件", "", "视频文件 (*.mp4 *.avi *.mov)")
        if file_path:
            self.video_thread.setup(self.model, file_path)
            self.video_thread.start()
            self.lbl_status.setText(f"文件模式：{file_path}")

    def update_frame(self, result):
        frame = result['frame']
        detections = result['detections']

        # 更新统计信息
        self.update_statistics(detections)

        # 显示处理后的帧
        self.display_image(frame)

        # 更新表格数据
        self.update_table(detections)

    def display_image(self, frame):
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = frame.shape
        bytes_per_line = ch * w
        q_img = QImage(frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
        self.lbl_video.setPixmap(QPixmap.fromImage(q_img))

    def update_fps(self, fps):
        self.lbl_fps.setText(f"FPS: {fps:.2f}")

    def update_statistics(self, detections):
        # 重置统计
        self.detection_counts = {}

        # 统计检测结果
        for det in detections:
            cls_name = det['class']
            self.detection_counts[cls_name] = self.detection_counts.get(cls_name, 0) + 1

        # 更新统计面板
        self.txt_statistics.clear()
        stats_text = "\n".join(
            [f"{cls}: {count}" for cls, count in self.detection_counts.items()])
        self.txt_statistics.setPlainText(stats_text)

    def update_table(self, detections):
        self.tableWidget.setRowCount(len(detections))
        for row, det in enumerate(detections):
            x1, y1, x2, y2 = det['bbox']
            items = [
                QTableWidgetItem(det['class']),
                QTableWidgetItem(f"{x1},{y1}"),
                QTableWidgetItem(f"{x2},{y2}"),
                QTableWidgetItem(f"{det['confidence']:.2f}")
            ]
            for col, item in enumerate(items):
                self.tableWidget.setItem(row, col, item)

    def stop_detection(self):
        self.video_thread.stop()
        self.lbl_status.setText("已停止")
        self.lbl_video.clear()
        self.tableWidget.clearContents()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
