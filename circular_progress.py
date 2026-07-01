import math
import sys
from PyQt5.QtCore import Qt, QRectF, QPropertyAnimation, pyqtProperty, QEasingCurve, QTimer
from PyQt5.QtGui import QPainter, QPen, QColor
from PyQt5.QtWidgets import QWidget, QApplication

class CircularProgressBar(QWidget):
    def __init__(self, parent=None, fps=60):
        super().__init__(parent)

        self._thickness = 12
        self._bg_color = QColor("#4c4a4aff")
        self._fg_color = QColor("#014ea6")
        self._text_color = QColor("#1C2BD4")

        self._is_indeterminate = False
        self._custom_text = None
        
        self._value = 0
        self._max = 100
        
        self._anim = QPropertyAnimation(self, b"value")
        self._anim.setDuration(500)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)

        # --- Indeterminate Mode Settings ---
        self._fps = fps
        self._anim_delay = int(1000 / self._fps)
        
        self._angle = 0.0          
        self._span = 20.0          
        self._time_step = 0.0      
        
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._update_indeterminate)

        self.setMinimumSize(120, 120)

    def getValue(self):
        return self._value

    def setValue(self, v):
        self._value = max(0, min(v, self._max))
        self.update()

    value = pyqtProperty(int, getValue, setValue)

    def setMaximum(self, m):
        self._max = max(1, m)

    def setProgress(self, v):
        """Switches to DETERMINATE mode and animates to percentage."""
        if self._is_indeterminate:
            self._is_indeterminate = False
            self._timer.stop()
            self.update()

        self._anim.stop()
        self._anim.setStartValue(self._value)
        self._anim.setEndValue(v)
        self._anim.start()

    def start_indeterminate_loader(self):
        """Switches to INDETERMINATE mode (spinner)."""
        self._is_indeterminate = True
        self._anim.stop()
        
        self._angle = 0
        self._span = 50
        self._time_step = 0
        
        if not self._timer.isActive():
            self._timer.start(self._anim_delay)
        
        self.update()

    def setText(self, text):
        """Sets custom text. Pass None to reset to default percentage."""
        self._custom_text = text
        self.update()

    def _update_indeterminate(self):
        self._time_step += 0.05
        wave = (math.sin(self._time_step) + 1) / 2
        
        min_span = 50
        max_span = 300
        new_span = min_span + (max_span - min_span) * wave
        
        span_change = new_span - self._span
        self._span = new_span
        
        self._angle -= 4 
        if span_change < 0:
            self._angle += span_change 
        
        if self._angle <= -360:
            self._angle += 360

        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        side = min(self.width(), self.height())
        if side <= 0:
            return

        thickness = min(self._thickness, side // 3)
        rect = QRectF(
            (self.width() - side) / 2 + thickness / 2,
            (self.height() - side) / 2 + thickness / 2,
            side - thickness,
            side - thickness
        )

        if rect.width() <= 0 or rect.height() <= 0:
            return

        pen = QPen(self._bg_color)
        pen.setWidth(thickness)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        painter.drawArc(rect, 0, 360 * 16)
        pen.setColor(self._fg_color)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)

        if self._is_indeterminate:
            start_angle_qt = int(self._angle * 16)
            span_angle_qt = int(-self._span * 16) 
            painter.drawArc(rect, start_angle_qt, span_angle_qt)
            display_text = self._custom_text if self._custom_text else ""
            
        else:
            span = int(360 * self._value / self._max)
            painter.drawArc(rect, 90 * 16, -span * 16)            
            display_text = self._custom_text if self._custom_text is not None else f"{self._value}%"

        if display_text:
            inner_diameter = side - thickness * 2
            base_font_size = int(inner_diameter * 0.25)
            factor = 4 / len(display_text)
            font_size = int(base_font_size * factor)

            font = painter.font()
            font.setPixelSize(font_size)
            painter.setFont(font)
            painter.setPen(self._text_color)
            painter.drawText(rect, Qt.AlignCenter, display_text)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    loader = CircularProgressBar()
    print("State: Indeterminate Mode")
    loader.setText("loader")
    loader.start_indeterminate_loader()
    loader.resize(300, 300)
    loader.show()


    # 2. Switch to Determinate (50%) after 3 seconds
    def switch_to_progress():
        print("State: Determinate Mode (50%)")
        loader.setText(None) # Reset text to allow percentage to show
        loader.setProgress(50)

    # 3. Switch to "Done" text after 6 seconds
    def switch_to_done():
        print("State: Determinate Mode (Done)")
        loader.setProgress(100)
        loader.setText("Done")

    QTimer.singleShot(3000, switch_to_progress)
    QTimer.singleShot(6000, switch_to_done)

    sys.exit(app.exec_())