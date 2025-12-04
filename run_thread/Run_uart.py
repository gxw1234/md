import sys
import serial
from PyQt5.QtWidgets import QApplication, QMainWindow, QTextEdit, QPushButton, QVBoxLayout, QWidget, QLineEdit
from PyQt5.QtCore import QThread, pyqtSignal
import binascii
FRAME_TAG_LOW = 0x58
FRAME_TAG_HIGH = 0x46
CMD_TYPE_EDITION = 0x02
CMD_TYPE_RES = 0x01
CMD_TYPE_LOG_LEVL = 0x03
CMD_A_PARAMETER = 0x13
CMD_HEART_BEAT = 0xFF
CMD_IDENTIFICACTION_RESULT = 0x10
CMD_OTA_RESULT = 0x06
CMD_POWER_STATE = 0x15
CMD_IDENTIFICACTION_TIME = 0x11
import datetime

# data_types_01 = {
#     '0': '系统初始化成功',
#     '10': '收到正确的命令',
#     '11': '数据帧格式错误',
#     '12': '数据帧参数错误',
#     '13': '命令帧执行错误',
#     '20': '切换至正常功耗',
#     '21': '切换至低功耗'
# }

data_types_01 = {
    '0': '系统初始化成功',
    '10': '收到正确的命令',
    '11': '数据帧格式错误',
    '12': '数据帧参数错误',
    '13': '命令帧执行错误',
    '20': '切换至正常功耗',
    '21': '切换至低功耗'
}

log_level_03 = {
    '0': '禁用日志打印',
    '45': '错误日志信息',
    '57': '警告日志信息',
    '49': '提示日志信息',
    '44': '调试日志信息',
    '56': '普通日志信息'
}



class SerialReceiver(QThread):
    frame_received = pyqtSignal(bytes)
    def __init__(self, port, baudrate):
        super().__init__()
        self.serial_port = serial.Serial(port, baudrate, timeout=0.4)
        self.running = True
        self.get_cmd_assemble_dict = {}
        self.receive_01 = []
        self.edition_02 = []
        self.log_level_03 = []
        self.Algorithm_parameter_13 = []
        self.Identification_result =[]
        self.heart_beat_ff = []
        self.Power_state_15 = []
        self.ota_state_06 = []

    def run(self):
        Residual_data = b''
        while self.running:
            try:
                data =self.serial_port.read_all()
                if data != b'':
                    # print(f'ser:{data.hex()}')
                    Residual_data = self.data_analysis(Residual_data +data)
                    # print(f'Residual_data:{Residual_data}')
            except:
                pass

    #命令帧反馈0x01
    def Command_frame_feedback(self, data):
        data_type = hex(data)[2:]
        type_message = data_types_01.get(data_type)

        if type_message !="收到正确的命令":

            self.receive_01.append(type_message)

    #固件 OTA升级返回 0x06
    def Command_frame_feedback_ota(self,data):
        if data == 0:
            self.ota_state_06.append("准备接收")
        elif data == 2:
            self.ota_state_06.append("OTA数据失败")
        elif data == 3:
            self.ota_state_06.append("OTA成功")
        elif data == 4:
            self.ota_state_06.append("OTA失败")
    def data_analysis(self,data_bytes):
        while True:
            if b'\x58\x46' in data_bytes :
                try:
                    if data_bytes[0] ==FRAME_TAG_LOW and  data_bytes[1] ==FRAME_TAG_HIGH:
                        line_len = int.from_bytes(data_bytes[2:4], 'little')
                        if line_len <= len(data_bytes):
                            data_type = data_bytes[8]
                            if CMD_TYPE_RES == data_type:
                                self.Command_frame_feedback(data_bytes[9])
                            elif CMD_TYPE_EDITION==data_type:
                                self.edition_02.append(data_bytes[9:line_len-1].hex())
                            elif CMD_TYPE_LOG_LEVL == data_type:
                                data_type = hex(data_bytes[9])[2:]
                                type_message = log_level_03.get(data_type)  # 默认值为 '未知数据类型'
                                self.log_level_03.append(type_message)
                            elif CMD_A_PARAMETER==data_type:
                                self.Algorithm_parameter_13.append(str(int.from_bytes(data_bytes[10:-1], byteorder='big')))
                            elif CMD_IDENTIFICACTION_RESULT==data_type:
                                Wakeup_state  =str(data_bytes[9])
                                self.Identification_result.append(Wakeup_state)
                                current_time = datetime.datetime.now()
                                # 格式化当前时间，包括毫秒部分
                                time_str = current_time.strftime("%H:%M:%S.%f")[:-3]
                                print(f'识别：{time_str}')

                            elif CMD_OTA_RESULT == data_type:

                                self.Command_frame_feedback_ota(data_bytes[9])


                            elif CMD_POWER_STATE == data_type:
                                self.Power_state_15.append(str(data_bytes[9]))

                            elif CMD_HEART_BEAT == data_type:
                                self.heart_beat_ff.append(data_bytes[9])

                            elif CMD_IDENTIFICACTION_TIME == data_type:

                                current_time = datetime.datetime.now()

                                # 格式化当前时间，包括毫秒部分
                                time_str = current_time.strftime("%H:%M:%S.%f")[:-3]

                                print(f'time:{data_bytes[9]}   识别超时  {time_str}')


                            data_bytes = data_bytes[line_len:]

                        else:
                            # print(f'当前数据不全，继续接收数据并追加到待解析数据中')
                            line_len = 0
                            break
                    else:
                        print("串口数据异常")
                        #当前数据开头未检测到58 46，继续检测后面的数据
                        data_bytes = data_bytes[1:]
                except:
                    break
            else:
                # print(f'当前数据中未检测到58 46')
                break
        return data_bytes
    def write_hex(self, hex_string):
        """将十六进制字符串转换为字节并写入串口"""
        try:
            byte_data = bytes.fromhex(hex_string)
            self.serial_port.write(byte_data)
            return True
        except ValueError:
            return False
    def stop(self):
        self.running = False
        self.serial_port.close()
    def get_cmd_assemble(self):
        get_cmd_assemble_dict = {
            key: value.copy()
            for key, value in {
            "01": self.receive_01,
            "02": self.edition_02,
            "03": self.log_level_03,
            "13": self.Algorithm_parameter_13,
            "FF": self.heart_beat_ff,
            "10":self.Identification_result,
            "15":self.Power_state_15,
            "06": self.ota_state_06
        }.items()
            if value
        }
        self.receive_01.clear()
        self.edition_02.clear()
        self.log_level_03.clear()
        self.Algorithm_parameter_13.clear()
        self.heart_beat_ff.clear()
        self.Identification_result.clear()
        self.Power_state_15.clear()
        self.ota_state_06.clear()
        return get_cmd_assemble_dict

    def clear_data(self):
        self.receive_01.clear()
        self.edition_02.clear()
        self.log_level_03.clear()
        self.Algorithm_parameter_13.clear()
        self.heart_beat_ff.clear()
        self.Identification_result.clear()
        self.Power_state_15.clear()
        self.ota_state_06.clear()
