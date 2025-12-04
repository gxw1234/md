import sys
import numpy as np
import collections
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
from PyQt5.QtCore import QThread, pyqtSignal
import pyqtgraph as pg

class DataGenerator(QThread):
    data_generated = pyqtSignal(np.ndarray)

    def run(self):
        while True:
            # 生成100个随机数
            new_data = np.random.uniform(1, 300, 100)
            self.data_generated.emit(new_data)  # 发射信号
            self.msleep(100)  # 每100ms生成一次数据

class PlotWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.num_points = 16000
        self.data_buffer = collections.deque(maxlen=self.num_points)

        # 创建一个 PlotWidget
        self.plot_widget = pg.PlotWidget()
        self.setLayout(QVBoxLayout())
        self.layout().addWidget(self.plot_widget)

        # 设置背景颜色
        self.plot_widget.setBackground('w')  # 设置背景为白色

        # 设置 Y 轴范围
        self.plot_widget.setYRange(1, 300)
        self.plot_widget.setXRange(0, self.num_points)

        # 初始化曲线（用空数据初始化）
        self.curve = self.plot_widget.plot([], pen=pg.mkPen('b', width=1))  # 设置蓝色线条

        # 设置网格
        self.plot_widget.showGrid(x=True, y=True, alpha=0.3)

        # 设置坐标轴标签
        self.plot_widget.setLabel('left', 'Value')
        self.plot_widget.setLabel('bottom', 'Samples')

    def update_plot(self, new_data):
        """更新绘图数据的方法"""
        self.data_buffer.extend(new_data)  # deque会自动处理滚动，超出maxlen的数据会被自动移除
        self.curve.setData(list(self.data_buffer))  # 更新曲线数据

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Real-time Data Plotting with PyQtGraph")

        # 创建数据生成器线程
        self.data_generator = DataGenerator()
        self.data_generator.data_generated.connect(self.update_plot)
        # 创建绘图小部件
        self.plot_widget = PlotWidget()
        self.setCentralWidget(self.plot_widget)
        self.data_generator.start()  # 启动线程
    def update_plot(self, new_data):
        self.plot_widget.update_plot(new_data)  # 调用更新绘图方法

if __name__ == '__main__':
    app = QApplication(sys.argv)
    main_window = MainWindow()
    main_window.show()
    sys.exit(app.exec_())
