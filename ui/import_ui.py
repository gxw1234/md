import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, QLabel,
                             QPushButton,QLineEdit,QGridLayout,QTextEdit,QTableWidget,QTableWidgetItem)
import os
from run_thread.Run_case import Run_all_case

class Interface(QMainWindow):
    def __init__(self, read_all_case_dict=None):
        super().__init__()
        self.read_all_case_dict = read_all_case_dict if read_all_case_dict is not None else {}
        self.init_ui()
        self.all_number_of_tests =0
        self.case_complete =0

    def init_ui(self):
        self.setWindowTitle('MD')
        self.resize(1000, 600)
        self.start_run_case = Run_all_case(self.read_all_case_dict)
        self.start_run_case.Progress_signal.connect(self.my_rogress_signal)
        self.start_run_case.one_case_complete.connect(self.my_one_case_complete)
        self.start_run_case.return_log_signal.connect(self.my_return_log_signal)
        self.start_run_case.one_case_start.connect(self.my_one_case_start)

        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)
        self.tableWidget = QTableWidget()

        self.tableWidget.setColumnCount(3)  # 设置表格列数
        self.tableWidget.setSelectionBehavior(QTableWidget.SelectRows)
        self.tableWidget.cellClicked.connect(self.my_on_cell_clicked)



        self.set_ui =QWidget()

        self.Progress_bar_label =QLabel()
        self.Progress_bar_label.setText("进度条")
        self.Progress_bar = QLineEdit()
        layout_Progress_bar = QGridLayout(self.set_ui)
        layout_Progress_bar.addWidget(self.tableWidget,0,0,1,2)
        layout_Progress_bar.addWidget(self.Progress_bar_label,1,0,1,1)
        layout_Progress_bar.addWidget(self.Progress_bar, 1, 1, 1, 1)
        self.show_ui = QWidget()
        self.show_log =QTextEdit()
        self.pass_button = QPushButton('PASS', self)
        self.fail_button = QPushButton('FAIL', self)
        self.pass_button.clicked.connect(self.on_fail_clicked)
        self.fail_button.clicked.connect(self.on_fail_clicked)
        layout_show_ui = QGridLayout(self.show_ui)
        layout_show_ui.addWidget(self.show_log,0,0,1,2)
        layout_show_ui.addWidget(self.pass_button, 1, 0, 1, 1)
        layout_show_ui.addWidget(self.fail_button, 1, 1, 1, 1)
        layout = QHBoxLayout(central_widget)

        # year_label = QLabel('2023', self)
        # layout.addWidget(year_label)
        #
        #
        # pass_button = QPushButton('PASS', self)
        # pass_button.clicked.connect(self.on_pass_clicked)
        # layout.addWidget(pass_button)
        # fail_button = QPushButton('FAIL', self)
        # fail_button.clicked.connect(self.on_fail_clicked)
        #
        layout.addWidget(self.set_ui)
        layout.addWidget(self.show_ui)



    def my_on_cell_clicked(self, row, column):
        self.show_log.clear()
        item = self.tableWidget.item(row, 2)
        if item is not None:
            self.show_log.setText(item.text());

    def my_one_case_start(self):
        self.show_log.clear()
    def my_return_log_signal(self,log_test):
        self.show_log.append(log_test +"\n")

    def my_one_case_complete(self,run_reuls,all_log):
        self.case_complete +=1
        self.Progress_bar.setText( str(self.case_complete) + "/" + str(self.all_number_of_tests))
        button_widget = self.tableWidget.cellWidget(self.case_complete-1, 1)  # 第二行，第二列
        if run_reuls:
            button_widget.setStyleSheet("background-color: green;")
            button_widget.setText("pass")
        else:
            button_widget.setStyleSheet("background-color: red;")
            button_widget.setText("fail")

        self.tableWidget.setItem(self.case_complete-1, 2, QTableWidgetItem(all_log))


    def my_rogress_signal(self,my_rogress_signal_test):
        self.all_number_of_tests = len(my_rogress_signal_test)
        self.Progress_bar.setText("0/" +str(my_rogress_signal_test))
        self.tableWidget.setRowCount(self.all_number_of_tests )
        for row in range(self.all_number_of_tests):
            item_name = QTableWidgetItem(my_rogress_signal_test[row])
            self.tableWidget.setItem(row, 0, item_name)  # 在第一列添加表格项
            button = QPushButton("Button")
            self.tableWidget.setCellWidget(row, 1, button)  # 在第二列添加按钮





    def on_pass_clicked(self):
        print("PASS button clicked.")
        self.start_run_case.stop()
        self.close()  # 关闭窗口

    def on_fail_clicked(self):
        print("FAIL button clicked.")
        self.close()  # 关闭窗口

    def runcase(self):
        self.start_run_case.start()

def main(read_all_case_dict:dict):
    app = QApplication(sys.argv)
    interface = Interface(read_all_case_dict)
    interface.show()
    interface.runcase()
    sys.exit(app.exec_())


if __name__ == '__main__':
    example_dict = {'case1': 'Passed', 'case2': 'Failed'}
    main(example_dict)
