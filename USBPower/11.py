import sys
import numpy as np
import pyqtgraph as pg
from pyqtgraph.Qt import QtWidgets


class MovableMeasurementExample(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        # 创建绘图窗口
        self.plot_widget = pg.PlotWidget()
        self.setCentralWidget(self.plot_widget)

        # 生成一些数据
        self.x = np.linspace(0, 10, 100)
        self.y = np.sin(self.x)

        # 绘制数据
        self.plot_widget.plot(self.x, self.y)

        # 创建两根可移动的测量线
        self.measurement_line1 = pg.InfiniteLine(angle=90, movable=True, pen='r')
        self.measurement_line2 = pg.InfiniteLine(angle=90, movable=True, pen='r')
        self.plot_widget.addItem(self.measurement_line1, ignoreBounds=True)
        self.plot_widget.addItem(self.measurement_line2, ignoreBounds=True)

        # 设置初始位置（x=3 和 x=7）
        self.measurement_line1.setPos(3)
        self.measurement_line2.setPos(7)

        # 连接信号以更新测量信息
        self.measurement_line1.sigPositionChanged.connect(self.update_measurement)
        self.measurement_line2.sigPositionChanged.connect(self.update_measurement)

        # 创建标签以显示测量信息
        self.distance_label = pg.TextItem(text="", anchor=(0, 1))
        self.plot_widget.addItem(self.distance_label)

        # 设置窗口
        self.setWindowTitle("PyQtGraph 可移动测量工具示例")
        self.resize(800, 600)

        # 初始化测量信息
        self.update_measurement()

    def update_measurement(self):
        # 获取两根线的位置
        x1 = self.measurement_line1.pos().x()
        x2 = self.measurement_line2.pos().x()

        # 计算距离
        distance = abs(x2 - x1)

        # 计算在两根线之间的点数和平均值
        points_in_range, average_y = self.get_points_and_average_in_range(x1, x2)

        # 更新标签
        self.distance_label.setText(f"距离: {distance:.2f}, 点数: {points_in_range}, 平均值: {average_y:.2f}")
        self.distance_label.setPos((x1 + x2) / 2, -1.5)  # 设置标签位置在两根线之间，y 坐标为 -1.5

    def get_points_and_average_in_range(self, x1, x2):
        # 获取在 x1 和 x2 之间的索引
        indices = np.where((self.x >= min(x1, x2)) & (self.x <= max(x1, x2)))[0]

        # 计算在范围内的点的数量
        points_count = len(indices)

        # 计算在范围内的 y 值的平均值
        if points_count > 0:
            average_y = np.mean(self.y[indices])
        else:
            average_y = 0  # 没有点时的默认值

        return points_count, average_y


if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = MovableMeasurementExample()
    window.show()
    sys.exit(app.exec_())
