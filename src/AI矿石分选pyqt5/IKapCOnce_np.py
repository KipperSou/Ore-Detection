# _*_ coding: utf-8 -*_
import IKapC
import IKapCDef
import os
import ctypes
import numpy as np
import cv2
import _thread

class IKapCOnce:
    def __init__(self):
        # Device handle
        self.m_hDev = ctypes.c_void_p(None)
        # Device stream
        self.m_hStream = ctypes.c_void_p(None)
        # Device buffer list
        self.m_hBuffer =ctypes.c_void_p(None)
        # Grab frame index
        self.m_hCurFrameIndex = ctypes.c_uint32(0)
        # Buffer data
        self.m_bufferData = ctypes.c_void_p(None)
        self.m_bufferNp = np.zeros(0)

        # Callback 
        self.StartOfStreamProc = ctypes.c_void_p(None)
        self.DevRemoveProc = ctypes.c_void_p(None)
        self.EndOfStreamProc = ctypes.c_void_p(None)
        self.EndOfFrameProc = ctypes.c_void_p(None)
        self.TimeOutFunc = ctypes.c_void_p(None)
        self.FrameLostFunc = ctypes.c_void_p(None)

    # main function
    def main(self):
        # Init IKapC environment
        #self.InitEnvironment()
        # Configure camera
        self.ConfigureCamera()
        
        while 1:
            pass

        # Create stream and buffer
        self.CreateStreamAndBuffer()

        # Configure stream
        self.ConfigureStream()

        # Wait run
        input()

        # Close camera
        self.CloseCamere()
        #self.ReleaseEnvironment()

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
                self.DevRemoveProc = ctypes.CFUNCTYPE(None, ctypes.c_void_p,ctypes.c_void_p)(self.cbOnDevRemove)
                res = IKapC.ItkDevRegisterCallback(self.m_hDev,b"DeviceRemove",
                    self.DevRemoveProc,self.m_hDev)
                self.CheckItkStatus(res)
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

        res,self.m_hBuffer = IKapC.ItkBufferNew(nWidth,nHeight,nFormat)
        self.CheckItkStatus(res)
        # Allocate stream handle for image grab
        res,self.m_hStream = IKapC.ItkDevAllocStream(self.m_hDev,0,self.m_hBuffer)
        self.CheckItkStatus(res)

        bufferSize = ctypes.c_uint32(0)
        res,bufferSize = IKapC.ItkBufferGetPrm(self.m_hBuffer,IKapCDef.ITKBUFFER_PRM_SIZE,bufferSize)
        self.CheckItkStatus(res)
        # Apply buffer data
        self.m_bufferData = ctypes.create_string_buffer(bufferSize)
        res,bufferNp = IKapC.ItkBufferToNumPy(self.m_hBuffer)
        self.CheckItkStatus(res)
        self.m_bufferNp = bufferNp.copy()

        if self.m_bufferData == None:
            print("Apply buffer data failure")
            os._exit(0)

    # Configure stream
    def ConfigureStream(self):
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
        self.EndOfFrameProc = ctypes.CFUNCTYPE(None, ctypes.c_void_p)(self.cbOnEndOfFrameProc)
        res = IKapC.ItkStreamRegisterCallback(self.m_hStream,IKapCDef.ITKSTREAM_VAL_EVENT_TYPE_END_OF_FRAME,self.EndOfFrameProc,ctypes.c_void_p(None))
        self.TimeOutFunc = ctypes.CFUNCTYPE(None, ctypes.c_void_p)(self.cbOnTimeOutFunc)
        res = IKapC.ItkStreamRegisterCallback(self.m_hStream,IKapCDef.ITKSTREAM_VAL_EVENT_TYPE_TIME_OUT,self.TimeOutFunc,ctypes.c_void_p(None))
        self.FrameLostFunc = ctypes.CFUNCTYPE(None, ctypes.c_void_p)(self.cbOnFrameLostFunc)
        res = IKapC.ItkStreamRegisterCallback(self.m_hStream,IKapCDef.ITKSTREAM_VAL_EVENT_TYPE_FRAME_LOST,self.FrameLostFunc,ctypes.c_void_p(None))
        #"""
        res = IKapC.ItkStreamStart(self.m_hStream,1)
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
        IKapC.ItkStreamRemoveBuffer(self.m_hStream,self.m_hBuffer)
        IKapC.ItkBufferFree(self.m_hBuffer)
        res = IKapC.ItkDevFreeStream(self.m_hStream)
        self.CheckItkStatus(res)

        # Close camera
        res = IKapC.ItkDevClose(self.m_hDev)  
        self.CheckItkStatus(res)
        
    def cbOnStartOfStreamProc(self,pParam):
        print("Start of stream")

    def cbOnEndOfStreamProc(self,pParam):
        print("End of stream")

    def cbOnEndOfFrameProc(self,pParam):
        
        bufferStatus = ctypes.c_uint32(0)
        bufferSize = ctypes.c_uint32(0)
        # Get buffer status
        res,bufferStatus= IKapC.ItkBufferGetPrm(self.m_hBuffer,IKapCDef.ITKBUFFER_PRM_STATE,bufferStatus)
        self.CheckItkStatus(res)
        if bufferStatus == IKapCDef.ITKBUFFER_VAL_STATE_FULL or bufferStatus == IKapCDef.ITKBUFFER_VAL_STATE_UNCOMPLETED:
            print("End of frame")
            #Save buffer
            res = IKapC.ItkBufferSave(self.m_hBuffer, b"image.raw", IKapCDef.ITKBUFFER_VAL_RAW)
            self.CheckItkStatus(res)
            
            # # Read buffer
            # res,bufferSize = IKapC.ItkBufferGetPrm(self.m_hBuffer,IKapCDef.ITKBUFFER_PRM_SIZE,bufferSize)
            # res = IKapC.ItkBufferRead(self.m_hBuffer,0,self.m_bufferData,bufferSize)
            
            # res,nWidth = IKapC.ItkDevGetInt64(self.m_hDev,b"Width")
            # self.CheckItkStatus(res)

            # res,nHeight = IKapC.ItkDevGetInt64(self.m_hDev,b"Height")
            # self.CheckItkStatus(res)

            # ctypes_pntr = ctypes.cast(self.m_bufferData, ctypes.POINTER(ctypes.c_ubyte))
            # arr_noowner = np.ctypeslib.as_array(ctypes_pntr, shape=(nHeight,nWidth,3))
            # cv2.cvtColor(arr_noowner,cv2.COLOR_BGR2RGB,arr_noowner)
            # cv2.imwrite("1.bmp",arr_noowner)
            res,bufferNp = IKapC.ItkBufferToNumPy(self.m_hBuffer)
            np.copyto(self.m_bufferNp,bufferNp)
            cv2.cvtColor(self.m_bufferNp,cv2.COLOR_BGR2RGB,self.m_bufferNp)
            cv2.imwrite("1.tif",self.m_bufferNp)
            cv2.imshow('camera', self.m_bufferNp)


    def cbOnTimeOutFunc(self,pParam):
        print("Grab timeout")

    def cbOnFrameLostFunc(self,pParam):
        print("Grab frame lost")

    def cbOnDevRemove(self,pParam,event_info):
        print("Dev removed.")
def grabThread():
    grab = IKapCOnce()
    grab.InitEnvironment()
    grab.main()
    grab.main()
    grab.main()
    grab.main()
    grab.ReleaseEnvironment()

_thread.start_new_thread(grabThread,())


# while 1:
#    pass
grab = IKapCOnce()
grab.main()

