import os
import struct
import hashlib
import random
"""
帧头说明
TYPE
 REG
 CMD
 DATA
 DCHK
名称 长度(byte)
说明
固定标记2 固定为FTAGL
= 0x58，FTAGH
= 0x46。
帧长度2 由两个字节组成，低字节在前，高字节在后；表示整个命令帧的
长度。
帧序号1 表示命令帧的序号，确保短时唯一。
帧头校验1 采用按字节累加和校验；即：
（FTAGL
+ FTAGH
+ FLENL
+ FLENH
+ FUID + LCHK）% 256 = 0
 2.2 帧数据说明
名称 长度(byte)
说明
类型1 命令帧为0xF0，响应帧为0xFF。
地址1 预留，固定为0x00。
4
 Copyright @2020 ANHUI LISTENAI Co., LTD All Rights Reserved
命令字1 表示命令帧/响应帧的命令字。
命令数据N 不同命令类型，有不同的命令数据结构，具体见：业务协议。
帧数据校
验1 采用按字节累加和校验；即：
（TYPE + REG + CMD + DATA + DCHK）% 256 = 0
"""

SLICE_SIZE =4096
import struct
class FrameHeader:
    def __init__(self, frame_length, frame_number):
        self.FTAGL = 0x58
        self.FTAGH = 0x46
        self.frame_length = frame_length
        self.frame_number = frame_number

        self.checksum = self.calculate_checksum()

    def calculate_checksum(self):
        FLENL = self.frame_length & 0xFF
        FLENH = (self.frame_length >> 8) & 0xFF
        crc = (16 ** 7 - (self.FTAGL + self.FTAGH + FLENL + FLENH + self.frame_number)) % 256
        return crc

    def to_bytes(self):
        FLENL = self.frame_length & 0xFF
        FLENH = (self.frame_length >> 8) & 0xFF
        return bytes([self.FTAGL, self.FTAGH, FLENL, FLENH, self.frame_number, self.checksum])


class FrameData:
    def __init__(self, frame_type, address, command, command_data):
        self.frame_type = frame_type  # 0xF0 for command frame, 0xFF for response frame
        self.address = address  # 固定为0x00
        self.command = command  # 命令字
        self.command_data = command_data  # 命令数据

    def calculate_data_checksum(self):

        checksum_data = self.frame_type + self.address + self.command + sum(self.command_data)
        crc = (16 ** 7 - checksum_data) % 256
        return crc

    def to_bytes(self):
        dchk = self.calculate_data_checksum()
        return bytes([self.frame_type, self.address, self.command]) + bytes(self.command_data) + bytes([dchk])


def calculate_md5(file_path):
    with open(file_path, "rb") as file:
        md5 = hashlib.md5()
        while chunk := file.read(8192):
            md5.update(chunk)
    return md5.digest()
def get_packet_count(file_path):
    with open(file_path, "rb") as f:
        data = f.read()
        packet_count = len(data) // 4096
    return struct.pack('<I', packet_count)

class ProtocolFrame:
    def __init__(self, frame_number:0, frame_type:0xF0, command:int, command_data:list):
        frame_data_length = 1 + 1 + 1 + len(command_data) + 1  # TYPE + ADDRESS + CMD + DATA + DCHK
        total_length = 6 + frame_data_length
        self.header = FrameHeader(total_length, frame_number)
        self.data = FrameData(frame_type, 0x00, command, command_data)
    def to_bytes(self):
        return self.header.to_bytes() + self.data.to_bytes()

# 版本查询 0x02
def get_version():
    command_data = [0x00]
    protocol_frame = ProtocolFrame(frame_number=0, frame_type=0xF0, command=0x02, command_data=command_data)
    return protocol_frame.to_bytes().hex().upper()

#    日志等级设置 0x03
def set_log_level(level:int):

    command_data = [int(str(level), 16)]
    protocol_frame = ProtocolFrame(frame_number=0, frame_type=0xF0, command=0x03, command_data=command_data)
    return protocol_frame.to_bytes().hex().upper()

#.1.3 算法参数设置 0x04   0x02 设置ESR超时
def set_esr(time_out:int):
    value = time_out
    byte_sequence = struct.pack("<i", value)
    int_array =  [0x02] + [byte for byte in byte_sequence]
    protocol_frame = ProtocolFrame(frame_number=0, frame_type=0xF0, command=0x04, command_data=int_array)
    return protocol_frame.to_bytes().hex().upper()

def set_algorithm_mode(mode:int):
    int_array =  [0x03] + [mode]
    protocol_frame = ProtocolFrame(frame_number=0, frame_type=0xF0, command=0x04, command_data=int_array)
    return protocol_frame.to_bytes().hex().upper()

def set_rouse(mode:int):
    int_array =  [0x04] + [mode]
    protocol_frame = ProtocolFrame(frame_number=0, frame_type=0xF0, command=0x04, command_data=int_array)
    return protocol_frame.to_bytes().hex().upper()

def get_rouse(sensitivity:int):
    int_array =  [sensitivity]
    protocol_frame = ProtocolFrame(frame_number=0, frame_type=0xF0, command=0x07, command_data=int_array)
    return protocol_frame.to_bytes().hex().upper()


#3.1.7心跳0xFF
def set_heart_beat():
    int_array =  [0]
    protocol_frame = ProtocolFrame(frame_number=0, frame_type=0xF0, command=0xFF, command_data=int_array)
    return protocol_frame.to_bytes().hex().upper()


def start_ota_head(file):
    # 获取二进制文件的大小
    file_size = os.path.getsize(file)
    file_size_bytes = struct.pack("<I", file_size)
    #md5
    md5_bytes = calculate_md5(file).hex()
    decimal_list =[ord(char) for char in md5_bytes]
    #包数
    Packet_number=get_packet_count(file)
    int_array = [0x01] +  list(file_size_bytes)  +decimal_list +list(Packet_number)
    protocol_frame = ProtocolFrame(frame_number=0, frame_type=0xF0, command=0x6, command_data=int_array)
    return protocol_frame.to_bytes().hex().upper()


#OTA数据
def start_ota_data(file):
    file_size = os.path.getsize(file)
    slices_count = file_size // 4096
    ota_data = []
    if file_size % 4096 != 0:
        slices_count += 1
    with open(file, "rb") as f:
        slice_no = 1
        slice_data = f.read(SLICE_SIZE)
        size = len(slice_data)
        while size > 0:
            md5_obj = hashlib.md5()
            md5_obj.update(slice_data)
            md5_bytes = md5_obj.hexdigest()
            decimal_list = [int(char, 16) for char in md5_bytes]
            int_array = [0x02] + list(size.to_bytes(length=2, byteorder="little")) + decimal_list + list(slice_data)
            protocol_frame = ProtocolFrame(frame_number=0, frame_type=0xF0, command=0x6, command_data=int_array)
            ota_data.append(protocol_frame.to_bytes().hex().upper())
            slice_data = f.read(SLICE_SIZE)
            size = len(slice_data)
            if size > 0:
                slice_no += 1
    return ota_data



def start_ota_data_random(file):
    file_size = os.path.getsize(file)
    slices_count = file_size // 4096
    random_number = random.randint(1, slices_count)
    ota_data = []
    if file_size % 4096 != 0:
        slices_count += 1
    with open(file, "rb") as f:
        slice_no = 1
        slice_data = f.read(SLICE_SIZE)
        size = len(slice_data)
        while size > 0:
            md5_obj = hashlib.md5()
            md5_obj.update(slice_data)
            md5_bytes = md5_obj.hexdigest()
            decimal_list = [int(char, 16) for char in md5_bytes]
            int_array = [0x02] + list(size.to_bytes(length=2, byteorder="little")) + decimal_list + list(slice_data)
            protocol_frame = ProtocolFrame(frame_number=0, frame_type=0xF0, command=0x6, command_data=int_array)
            ota_data.append(protocol_frame.to_bytes().hex().upper())
            slice_data = f.read(SLICE_SIZE)
            size = len(slice_data)
            if size > 0:
                slice_no += 1
                if random_number ==slice_no:
                    print(f'随机数：{random_number}')
                    break
    return ota_data


# 获取功耗状态 0x08
def get_Power_state():
    int_array =  [0 ,0 ]
    protocol_frame = ProtocolFrame(frame_number=0, frame_type=0xF0, command=0x08, command_data=int_array)
    return protocol_frame.to_bytes().hex().upper()


# 设置功耗状态 0x08
def set_Power_state(state):
    int_array =  [1 ,state ]
    protocol_frame = ProtocolFrame(frame_number=0, frame_type=0xF0, command=0x08, command_data=int_array)
    return protocol_frame.to_bytes().hex().upper()


#获取OTA状态
def get_ota_state():
    return '58 46 0B 00 FF 58 FF 00 06 03 F8'



#STM32 设置读取功耗时间
def stm32_get_read_voltage_cmd(number):
    int_array =  [0  ] + list(struct.pack('<H', number*1000))
    protocol_frame = ProtocolFrame(frame_number=0, frame_type=0xF0, command=0x05, command_data=int_array)
    return protocol_frame.to_bytes().hex().upper()


def frame_construct(cmd, data, fid=0, reg=0):
    header = bytearray()
    header.append(0x58)
    header.append(0x46)
    size = 10 + len(data)
    header += size.to_bytes(2, byteorder='little')
    header.append(fid)
    lchk = 0
    for ele in header:
        lchk += ele
    header.append(256 - lchk % 256)
    frame = bytearray()
    frame.append(0xf0)
    frame.append(reg)
    frame.append(cmd)
    if data:
        for x in data:
            frame.append(x)
    rchk = 0
    for ele in frame:
        rchk += ele
    frame.append(256 - rchk % 256)
    return header + frame




if __name__ == "__main__":

    protocol_bytes =get_version()
    # print(protocol_bytes)
    #
    print(get_version())
    print(set_Power_state(0))
    print(set_Power_state(1))
    print(set_Power_state(2))
    # print("版本查询:", protocol_bytes)
    # protocol_bytes =set_log_level(1)
    # print("版本查询:", protocol_bytes)
    ota_file =r'D:\py\md\ota\2.3.0.1006\ota_2.3.0.1006.bin'

    # print(start_ota_head(r'D:\py\md\ota\2.3.0.1006\ota_2.3.0.1006.bin'))
    # (start_ota_data(r'D:\py\md\ota\2.3.0.1006\ota_2.3.0.1006.bin'))

    print(get_Power_state())
    frame = frame_construct(0x05, AUTH_MSG.encode('utf-8'))
    print('Auth message:', frame.hex().upper())
