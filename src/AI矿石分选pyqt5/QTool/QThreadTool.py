import time

from PyQt5.QtCore import QThread, pyqtSignal, QUrl
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent


class VIDEOThread(QThread):
    """设置线程"""
    disp_thread_signal = pyqtSignal()
    play_audio_start_signal = pyqtSignal(bool)


    def __init__(self, parent=None):
        super().__init__(parent)

    def _argument(self, detect):
        self.detect = detect

    def run(self):
        # print('正在启动线程...')
        time.sleep(1)
        self.disp_thread_signal.emit()
        # self.detect_camera(self.detect)

    def detect_camera(self, detect):
        """detect_camera"""
        # print('detect_camera')
        detect()


class AudioPlayer(QThread):
    play_finished_signal = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.media_player = QMediaPlayer(None, QMediaPlayer.StreamPlayback)

    def _argument(self, file_path):
        """
        :param file_path:
        :return:
        """
        self.file_path = str(file_path)


    def run(self):
        url = QUrl.fromLocalFile(self.file_path)
        content = QMediaContent(url)
        self.media_player.setMedia(content)
        self.media_player.play()
        while self.media_player.state() == QMediaPlayer.PlayingState:
            self.msleep(100)
        self.play_finished_signal.emit()

