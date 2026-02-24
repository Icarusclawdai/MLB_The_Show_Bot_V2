"""
PyQt5 Settings GUI for MLB The Show Bot V2
Improved interface with difficulty presets and adaptive controls
"""

from typing import Callable, Dict, Any
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QLabel, QSlider, QSpinBox, QDoubleSpinBox, QCheckBox, QPushButton,
    QComboBox, QGroupBox, QFormLayout, QGridLayout
)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer

from config_manager import ConfigManager

# ============================================================================
# SETTINGS WINDOW V2
# ============================================================================

class SettingsWindowV2(QMainWindow):
    """Main settings window with improved tabs"""
    
    config_updated = pyqtSignal(dict)
    
    def __init__(self, config_manager: ConfigManager, callback: Callable):
        super().__init__()
        self.config_manager = config_manager
        self.config = config_manager.load()
        self.callback = callback
        
        self.setWindowTitle("MLB The Show 25 Bot V2 - Settings")
        self.setGeometry(100, 100, 1000, 750)
        
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        
        # Create tabs
        self.general_tab = GeneralTabV2(self.config)
        self.batting_tab = BattingTabV2(self.config)
        self.pitching_tab = PitchingTabV2(self.config)
        self.fielding_tab = FieldingTabV2(self.config)
        self.bot_tab = BotTabV2(self.config)
        
        self.tabs.addTab(self.general_tab, "General")
        self.tabs.addTab(self.batting_tab, "Batting")
        self.tabs.addTab(self.pitching_tab, "Pitching")
        self.tabs.addTab(self.fielding_tab, "Fielding")
        self.tabs.addTab(self.bot_tab, "Bot")
        
        # Buttons
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("Save Config")
        save_btn.clicked.connect(self.save_config)
        
        reset_btn = QPushButton("Reset to Defaults")
        reset_btn.clicked.connect(self.reset_config)
        
        button_layout.addStretch()
        button_layout.addWidget(save_btn)
        button_layout.addWidget(reset_btn)
        
        main_layout.addLayout(button_layout)
        self.statusBar().showMessage("Ready")
        
        # Auto-save
        self.auto_save_timer = QTimer()
        self.auto_save_timer.timeout.connect(self.auto_save)
        self.auto_save_timer.start(5000)
    
    def save_config(self):
        updated_config = {
            "general": self.general_tab.get_config(),
            "batting": self.batting_tab.get_config(),
            "pitching": self.pitching_tab.get_config(),
            "fielding": self.fielding_tab.get_config(),
            "bot": self.bot_tab.get_config(),
        }
        
        self.config_manager.save(updated_config)
        self.callback(updated_config)
        self.statusBar().showMessage("Config saved!")
    
    def auto_save(self):
        try:
            self.save_config()
        except:
            pass
    
    def reset_config(self):
        self.config_manager.reset_to_defaults()
        self.config = self.config_manager.load()
        self.refresh_all_tabs()
        self.statusBar().showMessage("Config reset to defaults")
    
    def refresh_all_tabs(self):
        self.general_tab.refresh(self.config)
        self.batting_tab.refresh(self.config)
        self.pitching_tab.refresh(self.config)
        self.fielding_tab.refresh(self.config)
        self.bot_tab.refresh(self.config)

# ============================================================================
# GENERAL TAB V2
# ============================================================================

class GeneralTabV2(QWidget):
    """General settings"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__()
        self.config = config.get("general", {})
        self.init_ui()
    
    def init_ui(self):
        layout = QFormLayout()
        
        # FPS
        fps_combo = QComboBox()
        fps_combo.addItems(["60", "120"])
        fps_combo.setCurrentText(str(self.config.get("fps", 60)))
        self.fps_combo = fps_combo
        layout.addRow("FPS:", fps_combo)
        
        # Overlay
        overlay_check = QCheckBox("Show Detection Overlay")
        overlay_check.setChecked(self.config.get("overlay_enabled", True))
        self.overlay_check = overlay_check
        layout.addRow("Overlay:", overlay_check)
        
        self.setLayout(layout)
    
    def get_config(self) -> Dict[str, Any]:
        return {
            "fps": int(self.fps_combo.currentText()),
            "overlay_enabled": self.overlay_check.isChecked(),
        }
    
    def refresh(self, config: Dict[str, Any]):
        self.config = config.get("general", {})
        self.fps_combo.setCurrentText(str(self.config.get("fps", 60)))
        self.overlay_check.setChecked(self.config.get("overlay_enabled", True))

# ============================================================================
# BATTING TAB V2
# ============================================================================

class BattingTabV2(QWidget):
    """Improved batting settings with difficulty presets"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__()
        self.config = config.get("batting", {})
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Difficulty preset
        difficulty_group = QGroupBox("Difficulty Preset")
        difficulty_layout = QFormLayout()
        
        difficulty_combo = QComboBox()
        difficulty_combo.addItems(["minors", "rookie", "all_star", "hall_of_fame", "legend", "goat"])
        difficulty_combo.setCurrentText(self.config.get("difficulty", "all_star"))
        self.difficulty_combo = difficulty_combo
        difficulty_layout.addRow("Difficulty:", difficulty_combo)
        
        difficulty_group.setLayout(difficulty_layout)
        layout.addWidget(difficulty_group)
        
        # Timing and swing
        timing_group = QGroupBox("Timing & Swing")
        timing_layout = QFormLayout()
        
        timing_slider = QSlider(Qt.Horizontal)
        timing_slider.setRange(-200, 200)
        timing_slider.setValue(self.config.get("timing_offset", 0))
        self.timing_slider = timing_slider
        timing_layout.addRow("Timing Offset (ms):", timing_slider)
        
        swing_combo = QComboBox()
        swing_combo.addItems(["normal", "power", "contact"])
        swing_combo.setCurrentText(self.config.get("swing_type", "normal"))
        self.swing_combo = swing_combo
        timing_layout.addRow("Swing Type:", swing_combo)
        
        timing_group.setLayout(timing_layout)
        layout.addWidget(timing_group)
        
        # Vertical adjustment (KEY FIX)
        vertical_group = QGroupBox("Vertical PCI Adjustment")
        vertical_layout = QFormLayout()
        
        vertical_slider = QSlider(Qt.Horizontal)
        vertical_slider.setRange(-100, 100)
        vertical_slider.setValue(self.config.get("vertical_adjustment", 0))
        self.vertical_slider = vertical_slider
        vertical_layout.addRow("Vertical Offset (%):", vertical_slider)
        
        vertical_group.setLayout(vertical_layout)
        layout.addWidget(vertical_group)
        
        # Release point box
        release_group = QGroupBox("Release Point Detection Box")
        release_layout = QFormLayout()
        
        release_x = QSpinBox()
        release_x.setRange(0, 3840)
        release_x.setValue(self.config.get("release_point_box", {}).get("x", 800))
        self.release_x = release_x
        release_layout.addRow("X Position:", release_x)
        
        release_y = QSpinBox()
        release_y.setRange(0, 2160)
        release_y.setValue(self.config.get("release_point_box", {}).get("y", 400))
        self.release_y = release_y
        release_layout.addRow("Y Position:", release_y)
        
        release_w = QSpinBox()
        release_w.setRange(20, 500)
        release_w.setValue(self.config.get("release_point_box", {}).get("width", 150))
        self.release_w = release_w
        release_layout.addRow("Width:", release_w)
        
        release_h = QSpinBox()
        release_h.setRange(20, 500)
        release_h.setValue(self.config.get("release_point_box", {}).get("height", 150))
        self.release_h = release_h
        release_layout.addRow("Height:", release_h)
        
        release_group.setLayout(release_layout)
        layout.addWidget(release_group)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def get_config(self) -> Dict[str, Any]:
        return {
            "difficulty": self.difficulty_combo.currentText(),
            "timing_offset": self.timing_slider.value(),
            "vertical_adjustment": self.vertical_slider.value(),
            "swing_type": self.swing_combo.currentText(),
            "release_point_box": {
                "x": self.release_x.value(),
                "y": self.release_y.value(),
                "width": self.release_w.value(),
                "height": self.release_h.value(),
            }
        }
    
    def refresh(self, config: Dict[str, Any]):
        self.config = config.get("batting", {})
        self.difficulty_combo.setCurrentText(self.config.get("difficulty", "all_star"))
        self.timing_slider.setValue(self.config.get("timing_offset", 0))
        self.vertical_slider.setValue(self.config.get("vertical_adjustment", 0))
        self.swing_combo.setCurrentText(self.config.get("swing_type", "normal"))

# ============================================================================
# PITCHING TAB V2
# ============================================================================

class PitchingTabV2(QWidget):
    """3-phase pitching settings"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__()
        self.config = config.get("pitching", {})
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        info_label = QLabel(
            "3-Phase Pitching:\n"
            "1. Bot selects pitch\n"
            "2. You aim with right stick\n"
            "3. Press pitch button to confirm\n"
            "4. Bot executes pinpoint automatically"
        )
        layout.addWidget(info_label)
        
        # Motion speeds per pitch
        speed_group = QGroupBox("Pinpoint Motion Speeds (seconds)")
        speed_layout = QFormLayout()
        
        pitch_types = ["4seam", "2seam", "slider", "curveball", "changeup", "sinker", "cutter"]
        self.speed_spinners = {}
        
        for pitch in pitch_types:
            spinner = QDoubleSpinBox()
            spinner.setRange(0.05, 1.0)
            spinner.setSingleStep(0.01)
            spinner.setValue(self.config.get(f"motion_speed_{pitch}", 0.08))
            self.speed_spinners[pitch] = spinner
            speed_layout.addRow(f"{pitch.capitalize()}:", spinner)
        
        speed_group.setLayout(speed_layout)
        layout.addWidget(speed_group)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def get_config(self) -> Dict[str, Any]:
        config = {}
        for pitch, spinner in self.speed_spinners.items():
            config[f"motion_speed_{pitch}"] = spinner.value()
        return config
    
    def refresh(self, config: Dict[str, Any]):
        self.config = config.get("pitching", {})
        for pitch, spinner in self.speed_spinners.items():
            spinner.setValue(self.config.get(f"motion_speed_{pitch}", 0.08))

# ============================================================================
# FIELDING TAB V2
# ============================================================================

class FieldingTabV2(QWidget):
    """Fielding settings"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__()
        self.config = config.get("fielding", {})
        self.init_ui()
    
    def init_ui(self):
        layout = QFormLayout()
        
        auto_throw_check = QCheckBox("Enable automatic throw meter stopping")
        auto_throw_check.setChecked(self.config.get("auto_throw", True))
        self.auto_throw_check = auto_throw_check
        layout.addRow("Auto-Throw:", auto_throw_check)
        
        auto_baserun_check = QCheckBox("Enable automatic baserunning")
        auto_baserun_check.setChecked(self.config.get("auto_baserunning", True))
        self.auto_baserun_check = auto_baserun_check
        layout.addRow("Auto-Baserunning:", auto_baserun_check)
        
        self.setLayout(layout)
    
    def get_config(self) -> Dict[str, Any]:
        return {
            "auto_throw": self.auto_throw_check.isChecked(),
            "auto_baserunning": self.auto_baserun_check.isChecked(),
        }
    
    def refresh(self, config: Dict[str, Any]):
        self.config = config.get("fielding", {})
        self.auto_throw_check.setChecked(self.config.get("auto_throw", True))
        self.auto_baserun_check.setChecked(self.config.get("auto_baserunning", True))

# ============================================================================
# BOT TAB V2
# ============================================================================

class BotTabV2(QWidget):
    """Bot automation settings"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__()
        self.config = config.get("bot", {})
        self.init_ui()
    
    def init_ui(self):
        layout = QFormLayout()
        
        full_auto_check = QCheckBox("Enable fully automated mode (auto batting, pitching, fielding, menu navigation)")
        full_auto_check.setChecked(self.config.get("full_automation", False))
        self.full_auto_check = full_auto_check
        layout.addRow("Full Automation:", full_auto_check)
        
        skip_cutscenes_check = QCheckBox("Skip cutscenes automatically")
        skip_cutscenes_check.setChecked(self.config.get("skip_cutscenes", True))
        self.skip_cutscenes_check = skip_cutscenes_check
        layout.addRow("Skip Cutscenes:", skip_cutscenes_check)
        
        self.setLayout(layout)
    
    def get_config(self) -> Dict[str, Any]:
        return {
            "full_automation": self.full_auto_check.isChecked(),
            "skip_cutscenes": self.skip_cutscenes_check.isChecked(),
        }
    
    def refresh(self, config: Dict[str, Any]):
        self.config = config.get("bot", {})
        self.full_auto_check.setChecked(self.config.get("full_automation", False))
        self.skip_cutscenes_check.setChecked(self.config.get("skip_cutscenes", True))
