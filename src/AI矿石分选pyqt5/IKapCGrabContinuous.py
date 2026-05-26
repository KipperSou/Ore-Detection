# _*_ coding: utf-8 -*_
import cv2
import numpy as np
# from PyQt5.QtCore import pyqtSignal, QObject

import IKapC
import IKapCDef
import os
import ctypes

from IKapCOnce import ItkBufferToNumPy
from yolov5 import YOLOv5

DEFINE_BUFFER_COUNT = 5

# class pyqtSignals(QObject):
#     image_signal = pyqtSignal(np.ndarray)


class IKapCGrabContinuous:

    def __init__(self):
        # Device handle
        self.m_hDev = ctypes.c_void_p(None)
        # Device stream
        self.m_hStream = ctypes.c_void_p(None)
        # Device buffer list
        self.m_hBufferList =[]
        # Grab frame index
        self.m_hCurFrameIndex = ctypes.c_uint32(0)
        # Buffer data
        self.m_bufferData = ctypes.c_void_p(None)

        # Callback
        self.StartOfStreamProc = ctypes.c_void_p(None)
        self.EndOfStreamProc = ctypes.c_void_p(None)
        self.EndOfFrameProc = ctypes.c_void_p(None)
        self.TimeOutFunc = ctypes.c_void_p(None)
        self.FrameLostFunc = ctypes.c_void_p(None)

    # main function
    # def main(self):
    def main(self, image_signal):
        # Init IKapC environment
        self.InitEnvironment()
        # Configure camera
        self.ConfigureCamera()

        # Create stream and buffer
        self.CreateStreamAndBuffer()

        # Configure stream
        self.ConfigureStream(image_signal)

        # Wait run
        # input()

        # Close camera
        # self.CloseCamere()
        # self.ReleaseEnvironment()

    # Check ikap return status
    def CheckItkStatus(self,res):
        if res != IKapCDef.ITKSTATUS_OK:
            print('Error code : %#x\n'%res)
            os._exit(0)

    # Init IKapC environment
    def InitEnvironment(self):
        res = IKapC.ItkManInitialize()
        self.CheckItkStatus(res)

    # Release IKapC environment
    def ReleaseEnvironment(self):
        IKapC.ItkManTerminate()

    # Configure camera and open camera
    def ConfigureCamera(self):
        res,numCameras = IKapC.ItkManGetDeviceCount()
        self.CheckItkStatus(res)
        #
        if numCameras == 0:
            return

        for nIndex in range(0,numCameras,1):
            res,devInfo = IKapC.ItkManGetDeviceInfo(nIndex)
            print(devInfo.FullName)
            if devInfo.DeviceClass == b'GigEVision' and devInfo.SerialNumber != b'':
                res,gvDevInfo = IKapC.ItkManGetGigEDeviceInfo(nIndex)
                res,self.m_hDev = IKapC.ItkDevOpen(nIndex,IKapCDef.ITKDEV_VAL_ACCESS_MODE_EXCLUSIVE)
                self.CheckItkStatus(res)
                if self.m_hDev.value == 0:
                    print("open device failure")
                    os._exit(0)
                break

    # Create stream and buffer
    def CreateStreamAndBuffer(self):
        nStreamCount = IKapC.ItkDevGetStreamCount(self.m_hDev)
        if nStreamCount == 0:
            print("Camera does not have image stream channel")
            os._exit(0)

        # get width and height
        res,nWidth = IKapC.ItkDevGetInt64(self.m_hDev,b"Width")
        self.CheckItkStatus(res)

        res,nHeight = IKapC.ItkDevGetInt64(self.m_hDev,b"Height")
        self.CheckItkStatus(res)

        res,strPixelFormat = IKapC.ItkDevToString(self.m_hDev,b"PixelFormat")
        self.CheckItkStatus(res)

        if strPixelFormat == b"Mono8":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_MONO8
        elif strPixelFormat == b"BayerGR8":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BAYER_GR8
        elif strPixelFormat == b"BayerRG8":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BAYER_RG8
        elif strPixelFormat == b"BayerGB8":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BAYER_GB8
        elif strPixelFormat == b"BayerBG8":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BAYER_BG8
        elif strPixelFormat == b"Mono10":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_MONO10
        elif strPixelFormat == b"Mono10Packed":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_MONO10PACKED
        elif strPixelFormat == b"BayerGR10":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BAYER_GR10
        elif strPixelFormat == b"BayerRG10":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BAYER_RG10
        elif strPixelFormat == b"BayerGB10":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BAYER_GB10
        elif strPixelFormat == b"BayerBG10":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BAYER_BG10
        elif strPixelFormat == b"BayerGR10Packed":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BAYER_GR10PACKED
        elif strPixelFormat == b"BayerRG10Packed":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BAYER_RG10PACKED
        elif strPixelFormat == b"BayerGB10Packed":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BAYER_GB10PACKED
        elif strPixelFormat == b"BayerBG10Packed":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BAYER_BG10PACKED
        elif strPixelFormat == b"Mono12":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_MONO12
        elif strPixelFormat == b"Mono12Packed":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_MONO12PACKED
        elif strPixelFormat == b"Mono14":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_MONO14
        elif strPixelFormat == b"Mono16":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_MONO16
        elif strPixelFormat == b"RGB8": # Color
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_RGB888
        elif strPixelFormat == b"RGB10":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_RGB101010
        elif strPixelFormat == b"RGB12":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_RGB121212
        elif strPixelFormat == b"RGB14":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_RGB141414
        elif strPixelFormat == b"RGB16":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_RGB161616
        elif strPixelFormat == b"BGR8":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BGR888
        elif strPixelFormat == b"BGR10":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BGR101010
        elif strPixelFormat == b"BGR12":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BGR121212
        elif strPixelFormat == b"BGR14":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BGR141414
        elif strPixelFormat == b"BGR16":
            nFormat = IKapCDef.ITKBUFFER_VAL_FORMAT_BGR161616
        else:
            print("Camera does not support pixel format %#s"%strPixelFormat)
            os._exit(0)

        res,hBuffer = IKapC.ItkBufferNew(nWidth,nHeight,nFormat)
        self.CheckItkStatus(res)
        self.m_hBufferList.append(hBuffer)
        # Allocate stream handle for image grab
        res,self.m_hStream = IKapC.ItkDevAllocStream(self.m_hDev,0,hBuffer)
        self.CheckItkStatus(res)
        #
        for i in range(1,DEFINE_BUFFER_COUNT,1):
            res,hBuffer = IKapC.ItkBufferNew(nWidth,nHeight,nFormat)
            self.CheckItkStatus(res)
            res = IKapC.ItkStreamAddBuffer(self.m_hStream,hBuffer)
            self.CheckItkStatus(res)
            self.m_hBufferList.append(hBuffer)

        bufferSize = ctypes.c_uint32(0)
        res,bufferSize = IKapC.ItkBufferGetPrm(hBuffer,IKapCDef.ITKBUFFER_PRM_SIZE,bufferSize)
        self.CheckItkStatus(res)
        # Apply buffer data
        self.m_bufferData = ctypes.create_string_buffer(bufferSize)
        if self.m_bufferData == None:
            print("Apply buffer data failure")
            os._exit(0)

    # Configure stream
    def ConfigureStream(self, image_signal=None):
        xferMode = ctypes.c_uint32(IKapCDef.ITKSTREAM_VAL_TRANSFER_MODE_SYNCHRONOUS_WITH_PROTECT)
        startMode = ctypes.c_uint32(IKapCDef.ITKSTREAM_VAL_START_MODE_NON_BLOCK)
        timeOut = ctypes.c_uint32(-1)

        res = IKapC.ItkStreamSetPrm(self.m_hStream,IKapCDef.ITKSTREAM_PRM_START_MODE,startMode)
        self.CheckItkStatus(res)
        res = IKapC.ItkStreamSetPrm(self.m_hStream,IKapCDef.ITKSTREAM_PRM_TRANSFER_MODE,xferMode)
        self.CheckItkStatus(res)
        res = IKapC.ItkStreamSetPrm(self.m_hStream,IKapCDef.ITKSTREAM_PRM_TIME_OUT,timeOut)
        self.CheckItkStatus(res)

        # Register stream callback
        #"""
        self.StartOfStreamProc = ctypes.CFUNCTYPE(None, ctypes.c_void_p)(self.cbOnStartOfStreamProc)
        res = IKapC.ItkStreamRegisterCallback(self.m_hStream,IKapCDef.ITKSTREAM_VAL_EVENT_TYPE_START_OF_STREAM,self.StartOfStreamProc,ctypes.c_void_p(None))
        self.EndOfStreamProc = ctypes.CFUNCTYPE(None, ctypes.c_void_p)(self.cbOnEndOfStreamProc)
        res = IKapC.ItkStreamRegisterCallback(self.m_hStream,IKapCDef.ITKSTREAM_VAL_EVENT_TYPE_END_OF_STREAM,self.EndOfStreamProc,ctypes.c_void_p(None))
        # self.EndOfFrameProc = ctypes.CFUNCTYPE(None, ctypes.c_void_p)(self.cbOnEndOfFrameProc)
        self.EndOfFrameProc = ctypes.CFUNCTYPE(None, ctypes.c_void_p)(lambda pParam:self.cbOnEndOfFrameProc(pParam, image_signal))
        res = IKapC.ItkStreamRegisterCallback(self.m_hStream,IKapCDef.ITKSTREAM_VAL_EVENT_TYPE_END_OF_FRAME,self.EndOfFrameProc,ctypes.c_void_p(None))
        self.TimeOutFunc = ctypes.CFUNCTYPE(None, ctypes.c_void_p)(self.cbOnTimeOutFunc)
        res = IKapC.ItkStreamRegisterCallback(self.m_hStream,IKapCDef.ITKSTREAM_VAL_EVENT_TYPE_TIME_OUT,self.TimeOutFunc,ctypes.c_void_p(None))
        self.FrameLostFunc = ctypes.CFUNCTYPE(None, ctypes.c_void_p)(self.cbOnFrameLostFunc)
        res = IKapC.ItkStreamRegisterCallback(self.m_hStream,IKapCDef.ITKSTREAM_VAL_EVENT_TYPE_FRAME_LOST,self.FrameLostFunc,ctypes.c_void_p(None))
        #"""
        res = IKapC.ItkStreamStart(self.m_hStream,IKapCDef.ITKSTREAM_CONTINUOUS)
        self.CheckItkStatus(res)

    # Close camera
    def CloseCamere(self):
        # Stop stream
        res = IKapC.ItkStreamStop(self.m_hStream)
        self.CheckItkStatus(res)
        # Unregister callback
        IKapC.ItkStreamUnregisterCallback(self.m_hStream, IKapCDef.ITKSTREAM_VAL_EVENT_TYPE_START_OF_STREAM)
        IKapC.ItkStreamUnregisterCallback(self.m_hStream, IKapCDef.ITKSTREAM_VAL_EVENT_TYPE_END_OF_STREAM)
        IKapC.ItkStreamUnregisterCallback(self.m_hStream, IKapCDef.ITKSTREAM_VAL_EVENT_TYPE_END_OF_FRAME)
        IKapC.ItkStreamUnregisterCallback(self.m_hStream, IKapCDef.ITKSTREAM_VAL_EVENT_TYPE_TIME_OUT)
        IKapC.ItkStreamUnregisterCallback(self.m_hStream, IKapCDef.ITKSTREAM_VAL_EVENT_TYPE_FRAME_LOST)
        # Remove buffer
        for i in range(0,DEFINE_BUFFER_COUNT,1):
            IKapC.ItkStreamRemoveBuffer(self.m_hStream,self.m_hBufferList[i])
            IKapC.ItkBufferFree(self.m_hBufferList[i])
        self.m_hBufferList.clear()
        res = IKapC.ItkDevFreeStream(self.m_hStream)
        self.CheckItkStatus(res)

        # Close camera
        res = IKapC.ItkDevClose(self.m_hDev)
        self.CheckItkStatus(res)

    def cbOnStartOfStreamProc(self,pParam):
        print("Start of stream")

    def cbOnEndOfStreamProc(self,pParam):
        print("End of stream")

    def cbOnEndOfFrameProc(self,pParam, image_signal):
        # print("End of frame", self.m_hCurFrameIndex.value)
        bufferStatus = ctypes.c_uint32(0)
        bufferSize = ctypes.c_uint32(0)
        hBuffer = self.m_hBufferList[self.m_hCurFrameIndex.value]
        # Get buffer status
        res,bufferStatus= IKapC.ItkBufferGetPrm(hBuffer,IKapCDef.ITKBUFFER_PRM_STATE,bufferStatus)
        self.CheckItkStatus(res)

        if bufferStatus == IKapCDef.ITKBUFFER_VAL_STATE_FULL or bufferStatus == IKapCDef.ITKBUFFER_VAL_STATE_UNCOMPLETED:
            """
            #Save buffer
            res = IKapC.ItkBufferSave(hBuffer, b"D:\\image.tif", IKapCDef.ITKBUFFER_VAL_TIFF)
            self.CheckItkStatus(res)
            """
            # Read buffer
            res,bufferSize = IKapC.ItkBufferGetPrm(hBuffer,IKapCDef.ITKBUFFER_PRM_SIZE,bufferSize)
            res = IKapC.ItkBufferRead(hBuffer,0,self.m_bufferData,bufferSize)
            # print('res', self.m_bufferData, type(self.m_bufferData), res,bufferSize)

            res = IKapC.ItkBufferSave(hBuffer, b"image.tiff", IKapCDef.ITKBUFFER_VAL_TIFF)
            self.CheckItkStatus(res)

            res, bufferNp = ItkBufferToNumPy(hBuffer)
            try:
                self.m_bufferNp = np.zeros((1024, 4096, 3), dtype=np.dtype(bufferNp.dtype))
            except:
                self.m_bufferNp = np.zeros((1024, 4096, 3), dtype=np.dtype(bufferNp.dtype))
            np.copyto(self.m_bufferNp, bufferNp)
            # print('cole', self.m_bufferNp)
            self.m_bufferNp = cv2.cvtColor(self.m_bufferNp, cv2.COLOR_BGR2RGB, self.m_bufferNp)
            # cv2.imwrite("1.tif", self.m_bufferNp)
            # print(type(self.m_bufferNp), image_signal)
            video_name = 'video_0.mp4'
            ret = True
            frame = self.m_bufferNp
            weights = "weights/yolov5s.pt"
            yolo = YOLOv5()
            yolo._argmuent(weights)
            result = detect_generator_frame(yolo, ret, frame, video_name, width=640, height=480, fps=0)

            # if image_signal is not None:
            #     image_signal.emit(self.m_bufferNp)
            if image_signal is not None:
                image_signal.emit(result)
            # cv_show(self.m_bufferNp)

            # img = cv2.resize(self.m_bufferNp, (640, 480))
            img = cv2.resize(result['frame'], (640, 480))
            # img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB, self.m_bufferNp)
            # img = cv2.cvtColor(self.m_bufferNp, cv2.COLOR_BGR2RGB)
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            # cv2.imshow("1.tif", img)
            # cv2.imshow("1.tif", result['frame'])
            # cv2.waitKey(1)
            # cv2.destroyAllWindows()


        self.m_hCurFrameIndex.value = (self.m_hCurFrameIndex.value + 1) % DEFINE_BUFFER_COUNT

    def cbOnTimeOutFunc(self,pParam):
        print("Grab timeout")

    def cbOnFrameLostFunc(self,pParam):
        print("Grab frame lost")


def detect_generator_frame(model, ret, frame, video_name, width=640, height=480, fps=0):
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    if fps == 0:
        fps = 30
    w1, h1 = frame.shape[1], frame.shape[0]
    if w1 == width:
        w = w1
    else:
        w = width
    if h1 == height:
        h = h1
    else:
        h = height
    out = cv2.VideoWriter('./static/download/' + video_name, fourcc, fps, (w, h))
    # while ret:
    xyxys, confs, cls_ids, class_counts, frame_copy = model.infer_and_draw(frame)
    out.write(frame)
    result = {
        'xyxys': xyxys,
        'confs': confs,
        'cls_ids': cls_ids,
        'class_counts': class_counts,
        'frame': frame,
        'frame_copy': frame_copy,
    }
    return result
        # yield result



def main_rtmp(image_signal=None):
    global grab
    # image_signal = sigal.image_signal
    grab = IKapCGrabContinuous()
    # grab.main()
    grab.main(image_signal)

def stop():
    global grab
    grab.CloseCamere()
    grab.ReleaseEnvironment()


def print_data(img):
    print('img', type(img))
    cv2.imshow('img', img)

def cv_show(image_signal, img):
    # cv2.imshow('img', img)

    image_signal.emit(img)
    # sigal.image_signal.connect(print_data)


if __name__ == '__main__':

    # sigal = pyqtSignals()
    # sigal.image_signal.connect(print_data)
    main_rtmp()

