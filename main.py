
from ui.import_ui import *

RUN__ = "run"
STATIC__ = "static"

"""
运行 casefunction文件目录下所有case
"""

temp_1 = "ota_case"
temp_2 = "dormancy_case"
temp_3 = "version_case"

config ={
    "串口":"COM4",
    "是否全部运行":False,
    "运行case名称":{temp_2},
    "运行tag":{RUN__ },
    "固件版本":"0200010a0200010a",
    "OTA版本" :""
}

main(config)


