#!/usr/bin/env python3
"""
MLB The Show 25 Automation Bot V2
Improved ball tracking, 3-phase pitching, game state detection, menu automation
Runs as Helios II CV Python script or standalone
"""

import sys
import json
import time
import threading
import cv2
import numpy as np
import mss
from collections import deque
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional, Tuple, Dict, Any
from enum import Enum

try:
    import vgamepad as vgp
except ImportError:
    print("WARNING: vgamepad not installed. Controller inputs will not work.")
    vgp = None

# ============================================================================
# ENUMS & CONSTANTS
# ============================================================================

class GameState(Enum):
    """Game states for automation"""
    UNKNOWN = "unknown"
    MENU = "menu"
    LOADING = "loading"
    LINEUP = "lineup"
    BATTING = "batting"
    PITCHING = "pitching"
    FIELDING = "fielding"
    GAME_OVER = "game_over"

class Difficulty(Enum):
    """Game difficulty levels with physics presets"""
    MINORS = "minors"
    ROOKIE = "rookie"
    ALL_STAR = "all_star"
    HALL_OF_FAME = "hall_of_fame"
    LEGEND = "legend"
    GOAT = "goat"

class SwingType(Enum):
    """Swing types"""
    NORMAL = "normal"
    POWER = "power"
    CONTACT = "contact"

class PitchSpeed(Enum):
    """Pitch speed ranges"""
    SLOW = "slow"       # <80 mph
    MEDIUM = "medium"   # 80-92 mph
    FAST = "fast"       # >92 mph

# ============================================================================
# DIFFICULTY PRESETS
# ============================================================================

DIFFICULTY_PRESETS = {
    Difficulty.MINORS: {
        "camera_focal_length": 3200,
        "gravity_modifier": 0.75,
        "rise_modifier": 0.65,
        "speed_mod_slow": 1.05,
        "speed_mod_medium": 1.02,
        "speed_mod_fast": 0.98,
    },
    Difficulty.ROOKIE: {
        "camera_focal_length": 3400,
        "gravity_modifier": 0.80,
        "rise_modifier": 0.70,
        "speed_mod_slow": 1.02,
        "speed_mod_medium": 1.00,
        "speed_mod_fast": 0.98,
    },
    Difficulty.ALL_STAR: {
        "camera_focal_length": 3600,
        "gravity_modifier": 0.83,
        "rise_modifier": 0.75,
        "speed_mod_slow": 1.00,
        "speed_mod_medium": 1.00,
        "speed_mod_fast": 1.00,
    },
    Difficulty.HALL_OF_FAME: {
        "camera_focal_length": 3800,
        "gravity_modifier": 0.85,
        "rise_modifier": 0.78,
        "speed_mod_slow": 0.98,
        "speed_mod_medium": 1.00,
        "speed_mod_fast": 1.02,
    },
    Difficulty.LEGEND: {
        "camera_focal_length": 4000,
        "gravity_modifier": 0.87,
        "rise_modifier": 0.80,
        "speed_mod_slow": 0.95,
        "speed_mod_medium": 0.98,
        "speed_mod_fast": 1.02,
    },
    Difficulty.GOAT: {
        "camera_focal_length": 4200,
        "gravity_modifier": 0.90,
        "rise_modifier": 0.82,
        "speed_mod_slow": 0.92,
        "speed_mod_medium": 0.95,
        "speed_mod_fast": 1.03,
    },
}

# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class DetectionState:
    """Current detection and game state"""
    game_state: GameState = GameState.UNKNOWN
    mode: str = "idle"
    fps: float = 0.0
    
    # Ball detection
    ball_detected: bool = False
    ball_position: Optional[Tuple[int, int]] = None
    ball_history: deque = None  # Last 30 frames
    predicted_landing: Optional[Tuple[int, int]] = None
    predicted_vertical_offset: float = 0.0
    
    # PCI tracking
    pci_position: Optional[Tuple[int, int]] = None
    
    # Hit history for adaptive adjustment
    recent_hits: deque = None  # Last 5 hit types
    vertical_adjustment: float = 0.0
    
    def __post_init__(self):
        if self.ball_history is None:
            self.ball_history = deque(maxlen=30)
        if self.recent_hits is None:
            self.recent_hits = deque(maxlen=5)

# ============================================================================
# SCREEN CAPTURE
# ============================================================================

class ScreenCapture:
    """Real-time screen capture"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.sct = mss.mss()
        self.monitor = self._get_monitor()
        self.last_frame_time = time.time()
        self.fps_samples = deque(maxlen=30)
    
    def _get_monitor(self):
        """Get capture monitor"""
        monitors = self.sct.monitors
        return monitors[1] if len(monitors) > 1 else monitors[0]
    
    def capture(self) -> Tuple[np.ndarray, float]:
        """Capture frame and return with FPS"""
        frame = np.array(self.sct.grab(self.monitor))
        frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
        
        # Calculate FPS
        now = time.time()
        delta = now - self.last_frame_time
        if delta > 0:
            self.fps_samples.append(1.0 / delta)
        self.last_frame_time = now
        fps = np.mean(self.fps_samples) if self.fps_samples else 0
        
        return frame, fps

# ============================================================================
# BALL DETECTION & TRACKING
# ============================================================================

class BallDetector:
    """Improved ball detection with better vertical tracking"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.batting_config = config.get("batting", {})
        self.release_box = self.batting_config.get("release_point_box", {})
    
    def detect_ball(self, frame: np.ndarray) -> Optional[Tuple[int, int]]:
        """Detect baseball"""
        if not self.release_box:
            return None
        
        x = self.release_box.get("x", 0)
        y = self.release_box.get("y", 0)
        w = self.release_box.get("width", 100)
        h = self.release_box.get("height", 100)
        
        roi = frame[y:y+h, x:x+w]
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        
        # Red/white baseball detection
        lower_red1 = np.array([0, 50, 50])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([170, 50, 50])
        upper_red2 = np.array([180, 255, 255])
        
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        mask = cv2.bitwise_or(mask1, mask2)
        
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            largest = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(largest)
            
            if area > 20:
                (cx, cy), radius = cv2.minEnclosingCircle(largest)
                return (int(x + cx), int(y + cy))
        
        return None
    
    def predict_trajectory(self, ball_history: deque, strike_zone: Dict) -> Tuple[Optional[Tuple[int, int]], float]:
        """
        Predict landing zone with VERTICAL offset accuracy
        Returns (landing_position, vertical_offset_from_center)
        """
        if len(ball_history) < 5:
            return None, 0.0
        
        positions = list(ball_history)
        x_coords = [p[0] for p in positions]
        y_coords = [p[1] for p in positions]
        
        try:
            t = np.arange(len(positions))
            x_fit = np.polyfit(t, x_coords, 2)  # Quadratic fit for curve
            y_fit = np.polyfit(t, y_coords, 2)
            
            # Project further into strike zone
            future_t = len(positions) + 15
            predicted_x = int(x_fit[0] * (future_t**2) + x_fit[1] * future_t + x_fit[2])
            predicted_y = int(y_fit[0] * (future_t**2) + y_fit[1] * future_t + y_fit[2])
            
            # Calculate vertical offset from strike zone center
            sz_center_y = strike_zone.get("y", 540)
            sz_height = strike_zone.get("height", 200)
            vertical_offset = (predicted_y - sz_center_y) / (sz_height / 2)
            
            return (predicted_x, predicted_y), vertical_offset
            
        except:
            return None, 0.0

# ============================================================================
# GAME STATE DETECTION
# ============================================================================

class GameStateDetector:
    """Detects game state from screen"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
    
    def detect_state(self, frame: np.ndarray) -> GameState:
        """Detect current game state"""
        # Placeholder: analyze screen for specific markers
        # In real implementation, use template matching or OCR
        
        # Check for common game state indicators
        h, w = frame.shape[:2]
        
        # Sample regions for specific UI elements
        # This is simplified; real implementation would be more robust
        
        # For now, return BATTING as default
        # In production, implement proper state detection
        return GameState.BATTING

# ============================================================================
# BATTING AUTOMATION (IMPROVED)
# ============================================================================

class BattingAutomation:
    """Improved batting with vertical adjustment and adaptive learning"""
    
    def __init__(self, controller, detector: BallDetector, config: Dict[str, Any]):
        self.controller = controller
        self.detector = detector
        self.config = config
        self.batting_config = config.get("batting", {})
        
        # Get difficulty preset
        difficulty = Difficulty(self.batting_config.get("difficulty", "all_star"))
        self.physics = DIFFICULTY_PRESETS[difficulty]
        
        self.timing_offset = self.batting_config.get("timing_offset", 0)
        self.vertical_adjustment = self.batting_config.get("vertical_adjustment", 0)
    
    def swing(self, frame: np.ndarray, state: DetectionState):
        """Execute swing with improved vertical targeting"""
        ball_pos = self.detector.detect_ball(frame)
        
        if ball_pos:
            state.ball_history.append(ball_pos)
            state.ball_detected = True
            
            # Predict landing with vertical offset accuracy
            strike_zone = self.batting_config.get("strike_zone", {})
            landing, vert_offset = self.detector.predict_trajectory(state.ball_history, strike_zone)
            
            if landing:
                state.predicted_landing = landing
                state.predicted_vertical_offset = vert_offset
                
                # Apply adaptive vertical adjustment
                adaptive_offset = self._get_adaptive_vertical_adjustment(state)
                final_vert_offset = vert_offset + adaptive_offset
                
                # Move PCI to predicted location with vertical correction
                self._position_pci(landing, final_vert_offset, strike_zone)
                
                # Determine swing type based on ball location
                swing_type = self._select_swing_type(landing, strike_zone)
                
                # Calculate and execute swing timing
                swing_delay = self._calculate_swing_timing(landing)
                time.sleep(swing_delay)
                
                # Swing
                self.controller.press_button("A", 0.05)
                state.ball_detected = False
    
    def _position_pci(self, landing: Tuple[int, int], vert_offset: float, strike_zone: Dict):
        """Position PCI accounting for vertical accuracy"""
        sz_x = strike_zone.get("x", 960)
        sz_y = strike_zone.get("y", 540)
        sz_w = strike_zone.get("width", 200)
        sz_h = strike_zone.get("height", 200)
        
        # Horizontal positioning
        stick_x = ((landing[0] - sz_x) / (sz_w / 2)) * 0.9
        
        # Vertical positioning with offset correction
        stick_y = (vert_offset * 0.9)
        
        stick_x = max(-1, min(1, stick_x))
        stick_y = max(-1, min(1, stick_y))
        
        self.controller.move_left_stick(stick_x, -stick_y)
    
    def _select_swing_type(self, landing: Tuple[int, int], strike_zone: Dict) -> SwingType:
        """Select swing type based on ball location"""
        sz_x = strike_zone.get("x", 960)
        sz_y = strike_zone.get("y", 540)
        sz_w = strike_zone.get("width", 200)
        sz_h = strike_zone.get("height", 200)
        
        # If ball is in middle-middle zone, use power swing
        if (abs(landing[0] - sz_x) < sz_w * 0.25 and 
            abs(landing[1] - sz_y) < sz_h * 0.25):
            return SwingType.POWER
        
        # If ball is way outside, take pitch
        if (abs(landing[0] - sz_x) > sz_w * 0.6 or 
            abs(landing[1] - sz_y) > sz_h * 0.6):
            self.controller.press_button("LB", 0.05)  # Take pitch
            return SwingType.CONTACT
        
        # Default to normal swing
        return SwingType.NORMAL
    
    def _get_adaptive_vertical_adjustment(self, state: DetectionState) -> float:
        """Adjust PCI vertically based on recent hit types"""
        # In production, track hit types from game state
        # For now, return user-configured adjustment
        return self.vertical_adjustment / 100.0
    
    def _calculate_swing_timing(self, landing_pos: Tuple[int, int]) -> float:
        """Calculate swing timing"""
        base_timing = 0.4
        timing_offset = self.timing_offset / 1000.0
        return max(0.1, base_timing + timing_offset)

# ============================================================================
# PITCHING AUTOMATION (3-PHASE)
# ============================================================================

class PitchingAutomation:
    """3-phase pitching: select → manual aim → confirm → auto execute"""
    
    def __init__(self, controller, config: Dict[str, Any]):
        self.controller = controller
        self.config = config
        self.pitching_config = config.get("pitching", {})
        
        # Pinpoint motion patterns (improved)
        self.pitch_patterns = {
            "4seam": [(0, -1), (0, -0.6), (0, -0.2), (0, 0)],
            "2seam": [(0.3, -1), (0.3, -0.6), (0.3, -0.2), (0.3, 0)],
            "slider": [(-0.6, -0.8), (-0.6, -0.4), (-0.6, 0), (-0.6, 0.1)],
            "curveball": [(-1, -1), (-1, -0.5), (-1, 0.2), (-1, 0.3)],
            "changeup": [(0, -0.6), (0, -0.3), (0, 0.1), (0, 0.2)],
            "sinker": [(0.2, -0.9), (0.2, -0.4), (0.2, 0.2), (0.2, 0.3)],
            "cutter": [(-0.2, -1), (-0.2, -0.5), (-0.2, -0.1), (-0.2, 0)],
        }
        
        self.phase = "select"  # select, aiming, executing
    
    def select_pitch(self, pitch_type: str) -> bool:
        """Phase 1: Select pitch and wait for player to aim"""
        self.phase = "aiming"
        print(f"🎯 Pitch selected: {pitch_type}")
        print("   -> Aim with right stick, then press button to confirm")
        return True
    
    def wait_for_aim_confirmation(self, timeout: float = 5.0) -> bool:
        """Phase 2: Wait for player to press button confirming aim"""
        print("   ⏳ Waiting for aim confirmation...")
        # In production, listen for input
        time.sleep(timeout)
        self.phase = "executing"
        return True
    
    def execute_pinpoint(self, pitch_type: str) -> bool:
        """Phase 3: Execute pinpoint motion automatically"""
        if pitch_type not in self.pitch_patterns:
            return False
        
        pattern = self.pitch_patterns[pitch_type]
        motion_speed = self.pitching_config.get(f"motion_speed_{pitch_type}", 0.08)
        
        print(f"   🎮 Executing pinpoint for {pitch_type}...")
        
        for motion_x, motion_y in pattern:
            scaled_x = motion_x * 0.85
            scaled_y = motion_y * 0.85
            
            self.controller.move_right_stick(scaled_x, scaled_y)
            time.sleep(motion_speed)
        
        # Release
        self.controller.move_right_stick(0, 0)
        self.phase = "select"
        return True

# ============================================================================
# FIELDING AUTOMATION
# ============================================================================

class FieldingAutomation:
    """Automated fielding with throw meter stopping"""
    
    def __init__(self, controller, config: Dict[str, Any]):
        self.controller = controller
        self.config = config
        self.fielding_config = config.get("fielding", {})
    
    def stop_throw_meter(self, frame: np.ndarray) -> bool:
        """Stop throw meter in green zone"""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        lower_green = np.array([35, 40, 40])
        upper_green = np.array([90, 255, 255])
        mask = cv2.inRange(hsv, lower_green, upper_green)
        
        if cv2.countNonZero(mask) > 100:
            self.controller.press_button("A", 0.03)
            return True
        return False

# ============================================================================
# CONTROLLER INPUT
# ============================================================================

class ControllerInput:
    """Virtual Xbox 360 controller"""
    
    def __init__(self):
        self.gamepad = None
        if vgp:
            try:
                self.gamepad = vgp.VX360Gamepad()
            except Exception as e:
                print(f"WARNING: vgamepad init failed: {e}")
    
    def move_left_stick(self, x: float, y: float):
        if not self.gamepad:
            return
        self.gamepad.left_stick_float(x, y)
        self.gamepad.update()
    
    def move_right_stick(self, x: float, y: float):
        if not self.gamepad:
            return
        self.gamepad.right_stick_float(x, y)
        self.gamepad.update()
    
    def press_button(self, button: str, duration: float = 0.05):
        if not self.gamepad:
            return
        
        button_map = {
            "A": self.gamepad.press_button_A,
            "B": self.gamepad.press_button_B,
            "X": self.gamepad.press_button_X,
            "Y": self.gamepad.press_button_Y,
            "LB": self.gamepad.press_button_LB,
            "RB": self.gamepad.press_button_RB,
        }
        
        if button in button_map:
            button_map[button]()
            self.gamepad.update()
            time.sleep(duration)
            
            release_map = {
                "A": self.gamepad.release_button_A,
                "B": self.gamepad.release_button_B,
                "X": self.gamepad.release_button_X,
                "Y": self.gamepad.release_button_Y,
                "LB": self.gamepad.release_button_LB,
                "RB": self.gamepad.release_button_RB,
            }
            release_map[button]()
            self.gamepad.update()

# ============================================================================
# CONFIGURATION MANAGER
# ============================================================================

class ConfigManager:
    """Manage bot configuration"""
    
    def __init__(self, config_path: str = "config.json"):
        self.config_path = Path(config_path)
        self.default_config = self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        return {
            "general": {
                "fps": 60,
                "overlay_enabled": True,
            },
            "batting": {
                "difficulty": "all_star",
                "timing_offset": 0,
                "vertical_adjustment": 0,
                "swing_type": "normal",
                "release_point_box": {
                    "x": 800, "y": 400, "width": 150, "height": 150,
                },
                "strike_zone": {
                    "x": 960, "y": 540, "width": 200, "height": 200,
                }
            },
            "pitching": {
                "motion_speed_4seam": 0.08,
                "motion_speed_2seam": 0.08,
                "motion_speed_slider": 0.10,
                "motion_speed_curveball": 0.12,
                "motion_speed_changeup": 0.09,
                "motion_speed_sinker": 0.08,
                "motion_speed_cutter": 0.09,
            },
            "fielding": {
                "auto_throw": True,
                "auto_baserunning": True,
            },
            "bot": {
                "full_automation": False,
                "skip_cutscenes": True,
            }
        }
    
    def load(self) -> Dict[str, Any]:
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                return self._merge_with_defaults(config)
            except Exception as e:
                print(f"Error loading config: {e}")
                return self.default_config.copy()
        else:
            self.save(self.default_config)
            return self.default_config.copy()
    
    def save(self, config: Dict[str, Any]) -> bool:
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False
    
    def _merge_with_defaults(self, config: Dict[str, Any]) -> Dict[str, Any]:
        merged = self.default_config.copy()
        for key, value in config.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key].update(value)
            else:
                merged[key] = value
        return merged

# ============================================================================
# MAIN BOT ENGINE
# ============================================================================

class MLBShowBotV2:
    """Main bot engine V2"""
    
    def __init__(self, config_path: str = "config.json"):
        self.config_manager = ConfigManager(config_path)
        self.config = self.config_manager.load()
        
        self.capture = ScreenCapture(self.config)
        self.detector = BallDetector(self.config)
        self.game_state_detector = GameStateDetector(self.config)
        self.controller = ControllerInput()
        
        self.batting = BattingAutomation(self.controller, self.detector, self.config)
        self.pitching = PitchingAutomation(self.controller, self.config)
        self.fielding = FieldingAutomation(self.controller, self.config)
        
        self.state = DetectionState()
        self.running = False
    
    def on_config_updated(self, new_config: Dict[str, Any]):
        """Callback when config is updated from GUI"""
        self.config = new_config
        self.batting.batting_config = new_config.get("batting", {})
        self.pitching.pitching_config = new_config.get("pitching", {})
        self.fielding.fielding_config = new_config.get("fielding", {})
        print("⚙️ Configuration updated")
    
    def start(self):
        """Start the bot"""
        self.running = True
        print("🤖 MLB The Show Bot V2 started")
        print("Press Ctrl+C to stop")
        self._run_detection_loop()
    
    def _run_detection_loop(self):
        """Main detection and automation loop"""
        while self.running:
            try:
                frame, fps = self.capture.capture()
                self.state.fps = fps
                
                # Detect game state
                self.state.game_state = self.game_state_detector.detect_state(frame)
                
                # Execute based on game state
                if self.state.game_state == GameState.BATTING:
                    self.batting.swing(frame, self.state)
                elif self.state.game_state == GameState.FIELDING:
                    self.fielding.stop_throw_meter(frame)
                
                # Show overlay if enabled
                if self.config.get("general", {}).get("overlay_enabled", True):
                    self._show_overlay(frame)
                
                # Limit FPS
                target_fps = self.config.get("general", {}).get("fps", 60)
                time.sleep(1.0 / target_fps * 0.5)
                
            except Exception as e:
                print(f"Error in detection loop: {e}")
                time.sleep(0.1)
    
    def _show_overlay(self, frame: np.ndarray):
        """Show detection overlay"""
        overlay = frame.copy()
        
        # Draw release box
        release_box = self.config.get("batting", {}).get("release_point_box", {})
        if release_box:
            x = release_box.get("x", 0)
            y = release_box.get("y", 0)
            w = release_box.get("width", 100)
            h = release_box.get("height", 100)
            cv2.rectangle(overlay, (x, y), (x+w, y+h), (0, 255, 0), 2)
        
        # Draw ball if detected
        if self.state.ball_detected and self.state.ball_position:
            cv2.circle(overlay, self.state.ball_position, 8, (0, 0, 255), 2)
        
        # Draw predicted landing
        if self.state.predicted_landing:
            cv2.circle(overlay, self.state.predicted_landing, 15, (255, 0, 0), 2)
        
        # Status text
        status = f"FPS: {self.state.fps:.1f} | State: {self.state.game_state.value} | Ball: {self.state.ball_detected}"
        cv2.putText(overlay, status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        cv2.imshow("MLB Bot V2 Detection", overlay)
        cv2.waitKey(1)
    
    def stop(self):
        """Stop the bot"""
        self.running = False
        cv2.destroyAllWindows()

# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    bot = MLBShowBotV2("config.json")
    
    try:
        bot.start()
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
        bot.stop()
