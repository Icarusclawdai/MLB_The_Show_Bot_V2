#!/usr/bin/env python3
"""
Launcher for MLB The Show Bot V2
Handles GUI + detection loop in separate threads
"""

import sys
from PyQt5.QtWidgets import QApplication
from config_manager import ConfigManager
from gui_v2 import SettingsWindowV2
from mlb_bot_v2 import MLBShowBotV2
import threading

def main():
    """Main entry point"""
    # Initialize bot
    bot = MLBShowBotV2("config.json")
    
    # Start GUI
    app = QApplication(sys.argv)
    config_manager = ConfigManager("config.json")
    
    settings_window = SettingsWindowV2(
        config_manager,
        bot.on_config_updated
    )
    settings_window.show()
    
    # Start bot detection loop in thread
    bot_thread = threading.Thread(target=bot.start, daemon=True)
    bot_thread.start()
    
    # Run GUI event loop
    try:
        sys.exit(app.exec_())
    except KeyboardInterrupt:
        print("\nShutting down...")
        bot.stop()

if __name__ == "__main__":
    main()
