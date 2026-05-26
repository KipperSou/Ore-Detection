# import serial
# import struct
#
# # 假设坐标值已经是正确的格式和范围
# coordinates = (0, 10, 108, 291)
#
# # 将坐标值打包为字节数据
# # 这里假设坐标值应该以16位整数发送
# data = struct.pack('>4H', *coordinates)
#
# # 配置串行端口参数
# ser = serial.Serial(
#     port='COM5',  # 适配器所在的串行端口
#     baudrate=115200,  # 波特率，设备支持的波特率
#     bytesize=serial.EIGHTBITS,  # 数据位
#     parity=serial.PARITY_EVEN,  # 校验位
#     stopbits=serial.STOPBITS_TWO,  # 停止位
#     timeout=1  # 读取超时时间
# )
#
# try:
#     # 打开串行端口
#     ser.open()
#
#     # 发送数据
#     ser.write(data)
#
#     # 这里你也可以读取设备的响应
#     # response = ser.read(size=EXPECTED_RESPONSE_SIZE)
#     # print(f"设备响应: {response}")
#
# finally:
#     # 关闭串行端口
#     ser.close()
import binascii
import json
import os
import sys
# 导入模块
import threading
import time
from pathlib import Path

import serial
import serial.tools.list_ports
from sympy.codegen import Print

# 自定义变量
port = "COM4"  # 端口号，根据自己实际情况输入，可以在设备管理器查看
bps = 115200  # 串口波特率，根据自己实际情况输入
timeout = 5  # 超时时间,None：永远等待操作，0为立即返回请求结果，其他值为等待超时时间(单位为秒）
rxdata = ''  # 接收的数据


# 扫描端口
def check_uart_port():
    port_list = list(serial.tools.list_ports.comports())
    # print(port_list)
    if len(port_list) == 0:
        print('无法处理uart端口')  # 无法处理uart端口
        return False
    else:
        for i in range(0, len(port_list)):
            print(port_list[i])
    return True


# 打开串口
def open_uart(port, bps):
    try:
        # 打开串口，并返回串口对象
        # uart = serial.Serial("COM4", dsrdtr=True)
        uart = serial.Serial(
            port=port,  # 适配器所在的串行端口
            baudrate=bps,  # 波特率，设备支持的波特率
            bytesize=serial.EIGHTBITS,  # 数据位
            parity=serial.PARITY_ODD,  # 校验位
            stopbits=serial.STOPBITS_TWO,  # 停止位

        )
        return uart
    except Exception as result:
        print("无法打开uart")
        print(result)
        return False


# 发送数据
# def uart_send_data(uart, txbuf):
def uart_send_data(uart, txbuf):
    # len = uart.write(txbuf.encode('utf-8'))  # 写数据

    # txbuf = "8E"
    data = bytes.fromhex(txbuf)  # 这里可以吗Y
    len = uart.write(data)  # 写数据
    # print(data)
    return len


# 关闭串口
def close_uart(uart):
    uart.close()

def send_data1(ser,txbuf):
    result = ser
    if result == False:
        return
    else:
        uart1 = result
    # len = uart_send_data(uart1, txbuf)
    len = uart_send_data(uart1, txbuf)
    print("send len: ", len)
    # time.sleep(1)
# 主函数
def send_data(txbuf):
    # 扫描端口
    result = check_uart_port()
    if result == False:
        return
    # 打开串口
    result = open_uart(port, bps, timeout)  # 端口、波特率时间
    if result == False:
        return
    else:
        uart1 = result
    # len = uart_send_data(uart1, txbuf)
    len = uart_send_data(uart1, txbuf)
    print("send len: ", len)
    # time.sleep(1)


def get_path_directory():
    # if getattr(sys, 'frozen', False):
    #     base_path = Path(sys.executable).parent
    #     return base_path
    # else:
        base_path = Path(Path.resolve(Path(__file__))).parent
        return base_path


def ensure_json_file_exists(file_path):
    """
    创建并写入空JSON对象
    """
    if not file_path.exists():
        with open(str(file_path), 'w') as file:
            json.dump({}, file)


def get_file_path():
    """get_file_path"""
    path = get_path_directory()
    print(path)
    json_file = path.joinpath("Config", "config.json")
    return json_file


def write_set_values(data):
    """
    写入json文件
    :param data:
    :param file_path:
    :return:
    """
    file_path = get_file_path()
    print(file_path)
    ensure_json_file_exists(file_path)
    with open(str(file_path), 'w') as file:
        json.dump(data, file, indent=4)
    file.close()


def recv_data():
    """
    读取json文件
    :param file_path:
    :return:
    """
    file_path = get_file_path()
    print(file_path)
    path = Path(str(file_path)).exists()
    if path:
        with open(file_path, 'rb') as file:
            try:
                data = json.load(file)
                file.close()
            except:
                data = {}
        return data


def get_available_serial_ports():
    """
    获取系统中所有可用的串口列表
    """
    ports = list(serial.tools.list_ports.comports())
    # 提取并返回串口名称列表
    return [port.device for port in ports]


def get_model_pt():
    """get_model_pt"""
    path = get_path_directory()

    weights = path.parent.joinpath("weights")
    pt_list = os.listdir(weights)
    pt_list = [file for file in pt_list if file.endswith('.pt')]
    pt_list.sort(key=lambda x: os.path.getsize(f'{weights}/' + x))
    return pt_list


def get_index(item):
    """get_index"""
    data = get_model_pt()
    index = data.index(item)
    return index


def get_dict_values(data):
    """get_dict_value"""
    val = list(data.values())[0]
    return val


def get_dict_value(key):
    """
    解析参数
    :param data:
    :param key:
    :return:
    """

    json_data = recv_data()
    print(json_data)
    datas = get_dict_values(json_data)
    print(datas)
    return datas[key]


def get_dict_item(number):
    """
    对浮点数进行四舍五入并保留两位小数
    :param number:
    :return:
    """
    rounded_number = round(number, 2)
    return rounded_number

def find_num_list(data, range_min, range_max):
    """
    :param data:
    :param range_min:
    :param range_max:
    :return:
    """
    numbers_in_range = [num for num in data if range_min < num < range_max]
    return numbers_in_range


def find_num_mix_list(data, range_mix):
    """
    :param data:
    :param range_mix:
    :return:
    """
    numbers_mix = [num for num in data if num < range_mix]
    return numbers_mix


if __name__ == '__main__':
    port = 'COM5'
    # 启动主函数
    txbuf = "8E"
    # binary_data = bytes.fromhex(txbuf)
    # ser.write(binary_data)
    # send_data()
    # check_uart_port()
    # print(open_uart('COM5', 115200, 0.25))
    # uart_receive_data()
    # path = get_model_pt()
    # print(path)
    # data = {"set_value":
    #             {"model_pt": "best.pt",
    #              "type_name": "\u9ad8\u5ea6",
    #              "class_name": "ore",
    #              "com_port": "COM5",
    #              "fps": 30,
    #              "value": 0,
    #              "times": 0,
    #              "size": 1,
    #              "width": 640,
    #              "height": 480,
    #              "iou": 0.25,
    #              "conf": 0.45
    #              }
    #         }
    # key = "conf"
    # val = get_dict_value(data, key)
    # print(val)
    # json_data = recv_data()
    # print(json_data)
    # val = get_dict_value(json_data, key)
    # val = get_dict_value(key)
    # print(val)
    # number = 0.65000000000000001
    # num = get_dict_item(number)
    # print(num)
    # lis = ['1', '2', '3', '4']
    # index = get_index("best.pt")
    # print(index)
    # datas = [[315, 311, 408, 452], [35, 319, 199, 479], [3, 52, 178, 213], [223, 60, 375, 263]]
    # # y2_data = [y2_data_list[3] for y2_data_list in datas]
    # y1_data = [y1_data_list[1] for y1_data_list in datas]
    # # y2_min = min(y2_data)
    # y1_max = max(y1_data)
    # # y2_min = 260
    # # data_list = [data_list for data_list in datas if data_list[1] > y2_min]
    # data_list = [data_list for data_list in datas if (640 - data_list[3]) < y1_max]
    # print(data_list, y1_max)
    path = get_path_directory()
    print(path.parent)

