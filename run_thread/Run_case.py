from PyQt5.QtCore import Qt, QDir, QSize, QRect,QTimer,pyqtSignal,QThread,QDateTime,QDate, QObject
from run_thread.Run_uart import SerialReceiver
import os
import importlib
import inspect
import sys

RUN_ = "run"
STATIC_ = "static"
module_dir = 'casefunction'

class Run_all_case(QThread):
    def __init__(self, read_all_case_dict=None,parent=None):
        super(Run_all_case,self).__init__(parent)
        self.read_all_case_dict= read_all_case_dict
        self.analyze_config(self.read_all_case_dict)
        self._serialReceiver = SerialReceiver(self.serial_port, 1500000)
        self._serialReceiver.start()
        self.directory = os.path.join(os.getcwd(), 'casefunction')
        sys.path.append(self.directory)
        self.save_log =""

    return_result_signal =  pyqtSignal( bool)
    return_log_signal = pyqtSignal(str)
    Progress_signal = pyqtSignal(list )
    one_case_complete =pyqtSignal(bool ,str)
    one_case_start = pyqtSignal()
    def return_log(self,log:str):
        self.save_log +=log
        self.return_log_signal.emit(log)

    def return_result(self, result:bool):
        self.return_log_signal.emit(result)

    def run(self):
        self.run_all_methods()

    def my_assert(self, Actual,Standard):


        return 0


    def stop(self):
        self._serialReceiver.stop()

    def analyze_config(self,case_config):
        self.serial_port = case_config.get('串口', '未指定串口，使用默认设置。')
        self.running_mode = "将运行所有测试用例." if case_config.get('是否全部运行', True) else "将只运行指定的测试用例."
        self.running_cases = case_config.get('运行case名称', [])
        self.ota_v =  case_config.get('OTA版本', "")
        self.fw_v = case_config.get('固件版本', "")

    def run_all_methods(self):
        for filename in os.listdir(self.directory):
            if filename.endswith('.py') and not filename.startswith('__')  :
                module_name = filename[:-3]
                if module_name in  self.running_cases:
                    print(f"-------Importing module---------: {module_name}")
                    module = importlib.import_module(module_name)
                    classes = inspect.getmembers(module, inspect.isclass)
                    instances_and_methods = []
                    total_methods_count = 0
                    method_names_list = []
                    for class_name, cls in classes:
                        if cls.__module__ == module.__name__:
                            instance = cls(self._serialReceiver,
                                           self.return_log,
                                           self.return_result
                                           )
                            methods = inspect.getmembers(instance, predicate=inspect.ismethod)
                            filtered_methods = [
                                (method_name, method) for method_name, method in methods
                                if method_name.startswith('MD_') and getattr(method, '_tag', None) == RUN_
                            ]
                            method_names_list.extend([method_name for method_name, _ in filtered_methods])
                            print(f'method_names_list:{method_names_list}')
                            total_methods_count += len(filtered_methods)
                            instances_and_methods.append((instance, filtered_methods))
                    self.Progress_signal.emit(method_names_list)
                    for instance, methods in instances_and_methods:
                        for method_name, method in methods:
                            print(f"Running method: {method_name} ")
                            self.one_case_start.emit()
                            run_reuls = method()
                            if run_reuls == None:
                                reuls =True
                            else:
                                reuls =run_reuls
                            self.one_case_complete.emit(reuls,self.save_log)
                            self.save_log = ""