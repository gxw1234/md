# uart.py
import time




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


# Logger.LEVEL = Logger.LEVEL_DEBUG
# logger = Logger('UART')
#
# ser = serial.Serial()
# # ser.port = '/dev/ttyS9'
# ser.port = 'COM4'
# ser.baudrate = 1500000
# ser.open()
#
# FRAME_HDR_LEN = 6
#
# logfp = open('20240822.log', 'wb')
#
# while True:
#     count = ser.in_waiting
#     if count > 0:
#         data = ser.read(count)
#         logger.debug(data.hex())
#         # logfp.write(data.hex().encode('utf-8'))
#         logfp.write('%d | {}\r\n'.format(data.hex(), count).encode('utf-8'))
#
#     time.sleep(0.2)
#
# logfp.close()
# ser.close()



FRAME_TAG_LOW = 0x58
FRAME_TAG_HIGH = 0x46
def data_analysis( data_bytes):
    while True:

        if b'\x58\x46' in data_bytes:
            try:
                if data_bytes[0] == FRAME_TAG_LOW and data_bytes[1] == FRAME_TAG_HIGH:
                    line_len = int.from_bytes(data_bytes[2:4], 'little')
                    print(f'len:{line_len}')
                    if line_len <= len(data_bytes):
                        data_type = data_bytes[8]
                        print(f'data_type:{data_type}')
                        if 1 == data_type:
                            print(f'------1111111-------')
                        elif 0x05 == data_type:
                            target_bytes = data_bytes[10:14]
                            print(f'--:{target_bytes}')
                            # 将目标字节序列转换为整数
                            result = int.from_bytes(target_bytes, byteorder='little')
                            print(result)
                            print(f'result:{int(result/10000)}')

                        data_bytes = data_bytes[line_len:]
                        print(data_bytes.hex())

                    else:
                        # print(f'当前数据不全，继续接收数据并追加到待解析数据中')
                        line_len = 0
                        break
                else:
                    print("串口数据异常")
                    # 当前数据开头未检测到58 46，继续检测后面的数据
                    data_bytes = data_bytes[1:]
            except:
                break
        else:
            # print(f'当前数据中未检测到58 46')
            break
    return data_bytes
def hex_to_string(hex_str):
    # 将十六进制字符串转换为字节码
    hex_bytes = bytes.fromhex(hex_str)

    # 尝试使用'latin-1'编码解码字节码
    try:
        ascii_str = hex_bytes.decode('utf-8')
    except UnicodeDecodeError:
        ascii_str = hex_bytes.decode('latin-1')

    return ascii_str
def hex_to_bytes(hex_str):
    # 将十六进制字符串转换为字节码
    hex_bytes = bytes.fromhex(hex_str)
    return hex_bytes
# 输入的十六进制字符串
a = "58460b000057ff00010000"

# 转换为字节码
b = hex_to_bytes(a)


data_analysis(b)
