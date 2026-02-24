"""
Configuration Management for MLB The Show Bot V2
"""

import json
from pathlib import Path
from typing import Dict, Any

class ConfigManager:
    """Manages bot configuration"""
    
    def __init__(self, config_path: str = "config.json"):
        self.config_path = Path(config_path)
        self.default_config = self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Return default configuration"""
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
                    "x": 800,
                    "y": 400,
                    "width": 150,
                    "height": 150,
                },
                "strike_zone": {
                    "x": 960,
                    "y": 540,
                    "width": 200,
                    "height": 200,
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
        """Load config from file, or return defaults if not found"""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                # Merge with defaults to ensure all keys exist
                return self._merge_with_defaults(config)
            except Exception as e:
                print(f"Error loading config: {e}")
                return self.default_config.copy()
        else:
            # Create default config file
            self.save(self.default_config)
            return self.default_config.copy()
    
    def save(self, config: Dict[str, Any]) -> bool:
        """Save config to file"""
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False
    
    def reset_to_defaults(self) -> bool:
        """Reset config to defaults"""
        return self.save(self.default_config.copy())
    
    def _merge_with_defaults(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Merge loaded config with defaults to ensure all keys exist"""
        merged = self.default_config.copy()
        
        for key, value in config.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key].update(value)
            else:
                merged[key] = value
        
        return merged
