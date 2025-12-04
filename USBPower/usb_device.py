"""
设备层：按固定路径加载库，并提供设备相关函数封装（与 USB2SPI_Test 分层一致）。
保持现有 API 名称与路径习惯（Windows 使用 USB_G2X.dll）。
"""

from ctypes import *
import platform
import os
# 定义设备信息结构体
class DeviceInfo(Structure):
    _fields_ = [
        ("serial", c_char * 64),
        ("description", c_char * 128),
        ("manufacturer", c_char * 128),
        ("vendor_id", c_ushort),
        ("product_id", c_ushort),
        ("device_id", c_int)
    ]

# 定义详细设备信息结构体（匹配C代码中的DEVICE_INFO）
class DEVICE_INFO(Structure):
    _fields_ = [
        ("DllName", c_char * 32),            # DLL名称字符串
        ("DllBuildDate", c_char * 32),       # DLL编译时间字符串
        ("DllVersion", c_int),               # DLL版本号
        ("FirmwareName", c_char * 32),       # 设备固件名称字符串
        ("FirmwareBuildDate", c_char * 32),  # 设备固件编译时间字符串
        ("HardwareVersion", c_int),          # 硬件版本号
        ("FirmwareVersion", c_int),          # 设备固件版本号
        ("SerialNumber", c_int * 3),         # 适配器序列号
        ("Functions", c_int)                 # 适配器当前具备的功能
    ]
# 加载库（动态路径检测）
if platform.system() == "Windows":
    current_dir = os.path.dirname(os.path.abspath(__file__))        
    if "64bit" in platform.architecture()[0]:
        windll.LoadLibrary(os.getcwd() + "/libs/windows/x86_64/libusb-1.0.dll")
        USB_Lib = windll.LoadLibrary(os.getcwd() + "/libs/windows/x86_64/USB_G2X.dll")
        print("成功从libs/windows/x86_64/目录加载DLL")
    else:
        windll.LoadLibrary(os.getcwd() + "/libs/windows/x86/libusb-1.0.dll")
        USB_Lib = windll.LoadLibrary(os.getcwd() + "/libs/windows/x86/USB_G2X.dll")
        print("成功从libs/windows/x86/目录加载DLL")

elif platform.system() == "Darwin":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    dylib_path = os.path.join(current_dir, "libUSB_G2X.dylib")
    USB_Lib = cdll.LoadLibrary(dylib_path)
elif platform.system() == "Linux":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    so_path = os.path.join(current_dir, "libUSB_G2X.so")
    USB_Lib = cdll.LoadLibrary(so_path)
else:
    raise SystemExit("unsupported system")

# ===================================================
# 函数: USB_ScanDevices
# 描述: 扫描并获取符合条件的USB设备信息
# 参数:
#   pDevices: 设备信息结构体数组，用于存储扫描到的设备信息
#   max_devices: 数组的最大容量，指定最多能存储多少个设备信息
# 返回值:
#   >=0: 实际扫描到的设备数量
#   <0: 发生错误，返回错误代码
# ===================================================
def USB_ScanDevices(pDevices, max_devices):
    return USB_Lib.USB_ScanDevices(pDevices, max_devices)

# ===================================================
# 函数: USB_OpenDevice
# 描述: 打开USB设备连接
# 参数:
#   serial_param: 设备序列号，如果为None则打开第一个可用设备
# 返回值:
#   >=0: 设备ID，表示成功打开
#   <0: 打开失败，返回错误代码
# ===================================================
def USB_OpenDevice(serial_param):
    return USB_Lib.USB_OpenDevice(serial_param)

# ===================================================
# 函数: USB_CloseDevice
# 描述: 关闭USB设备连接
# 参数:
#   serial_param: 设备序列号
# 返回值:
#   =0: 设备成功关闭
#   <0: 关闭失败，返回错误代码
# ===================================================
def USB_CloseDevice(serial_param):
    return USB_Lib.USB_CloseDevice(serial_param)

# ===================================================
# 函数: USB_FindDeviceBySerial
# 描述: 通过序列号查找设备
# 参数:
#   serial_param: 设备序列号
# 返回值:
#   >=0: 设备ID，表示找到设备
#   <0: 未找到设备或发生错误
# ===================================================
def USB_FindDeviceBySerial(serial_param):
    return USB_Lib.USB_FindDeviceBySerial(serial_param)

# ===================================================
# 函数: USB_IsDeviceOpen
# 描述: 检查设备是否已打开
# 参数:
#   device_id: 设备ID
# 返回值:
#   1: 设备已打开
#   0: 设备未打开
# ===================================================
def USB_IsDeviceOpen(device_id):
    return USB_Lib.USB_IsDeviceOpen(device_id)

# ===================================================
# 函数: USB_GetDeviceCount
# 描述: 获取当前连接的设备数量
# 参数:
#   无
# 返回值:
#   >=0: 当前设备数量
# ===================================================
def USB_GetDeviceCount():
    return USB_Lib.USB_GetDeviceCount()

# ===================================================
# 函数: USB_GetDeviceInfo
# 描述: 获取设备详细信息，包括DLL和固件信息
# 参数:
#   serial_param: 设备序列号
#   dev_info: DEVICE_INFO结构体指针，用于接收设备信息
#   func_str: 功能字符串缓冲区，用于接收设备支持的功能描述
# 返回值:
#   =0: 成功获取设备信息
#   <0: 获取失败，返回错误代码
# ===================================================
def USB_GetDeviceInfo(serial_param, dev_info, func_str):
    return USB_Lib.USB_GetDeviceInfo(serial_param, dev_info, func_str)

# ===================================================
# 函数: USB_SetLogging
# 描述: 设置USB调试日志输出开关
# 参数:
#   enable: 日志开关，1=启用日志，0=禁用日志
# 返回值:
#   无返回值
# ===================================================
def USB_SetLogging(enable):
    return USB_Lib.USB_SetLogging(enable)

# ===================================================
# 函数: USB_ScanDevice
# 描述: 扫描USB设备数量（兼容性函数）
# 参数:
#   无
# 返回值:
#   >=0: 当前设备数量
# ===================================================
def USB_ScanDevice():
    return USB_GetDeviceCount()
