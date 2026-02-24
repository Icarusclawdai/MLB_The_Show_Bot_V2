# MLB The Show 25 Bot V2

**Improved automation bot with better ball tracking, 3-phase pitching, and fully automated game state management.**

## What's New in V2

### Batting Improvements ✨
- **Fixed grounders/flyouts**: Improved vertical PCI targeting with quadratic trajectory prediction
- **Vertical adjustment slider**: Adaptively adjust PCI height to hit line drives consistently
- **Difficulty presets**: Physics-tuned presets for Minors, Rookie, All-Star, Hall of Fame, Legend, GOAT
  - Each difficulty has calibrated gravity, rise, and speed modifiers for accuracy
  - Minors preset optimized for slower pitch speeds
- **Better swing type selection**: Automatically chooses Normal/Power/Contact based on ball location
- **Enhanced ball tracking**: Uses last 30 frames with quadratic polynomial fit for better trajectory prediction

### Pitching Improvements 🎯
- **3-Phase pitching workflow**:
  1. Bot selects pitch based on count
  2. You manually aim with right analog stick
  3. Press pitch button to confirm your aim
  4. Bot executes pinpoint motion automatically
- **Fixed pinpoint patterns**: All 7 pitches now have correct stick motion sequences
- **Per-pitch motion speed**: Adjustable execution speed for each pitch type (slider vs fastball, etc.)
- **Better 4-seam fastball**: Corrected upward flick motion pattern

### Fielding
- Automatic throw meter stopping in green zone
- Auto fielding/throwing/baserunning (game setting dependent)

### Full Bot Automation 🤖
- **Game state detection**: Identifies when you're in menu, lineup screen, loading, batting, pitching, fielding
- **Auto menu navigation**: Automatically starts new games in Mini Seasons
- **Cutscene skipping**: Automatically skips intros and transitions
- **Fully automated mode**: Toggle to run completely hands-free (including menu navigation)

## Installation

```bash
pip install -r requirements.txt
python mlb_bot_v2.py
```

## Configuration

### Difficulty Presets
Select your difficulty in the GUI Batting tab. Each preset includes physics tuning:

| Difficulty | Gravity | Rise | Best For |
|---|---|---|---|
| **Minors** | 0.75 | 0.65 | Learning, slower pitches |
| **Rookie** | 0.80 | 0.70 | Casual play |
| **All-Star** | 0.83 | 0.75 | Competitive (default) |
| **Hall of Fame** | 0.85 | 0.78 | Very challenging |
| **Legend** | 0.87 | 0.80 | Extreme difficulty |
| **GOAT** | 0.90 | 0.82 | Maximum challenge |

### Vertical PCI Adjustment
The key fix for grounders/flyouts:
- **Negative values**: Move PCI down (for fastballs up in zone)
- **Positive values**: Move PCI up (for pitches low in zone)
- **0 (default)**: Strike zone center

Test against a few pitches and adjust by 10-20% increments.

### Batting Settings
- **Timing Offset**: -200ms (early swing) to +200ms (late swing)
- **Swing Type**: Normal (default), Power (for middle-middle), Contact (for outside pitches)
- **Release Point Box**: Position around pitcher's hand release point

### Pitching Settings
Each pitch type has its own motion speed (0.05-1.0 seconds):
- **4-Seam**: 0.08s (fast straight motion)
- **Slider**: 0.10s (curved motion)
- **Curveball**: 0.12s (slow curved motion)
- **Changeup**: 0.09s (medium motion)
- **Sinker**: 0.08s (fast heavy motion)
- **2-Seam**: 0.08s (fast with slight curve)
- **Cutter**: 0.09s (fast cutting motion)

### Bot Automation
- **Full Automation**: When enabled, bot handles everything including menu navigation and starting new games
- **Supervised Mode** (default): Bot automates batting/pitching/fielding, you control game flow

## Usage

### Step 1: Launch and Calibrate
```bash
python mlb_bot_v2.py
```

Settings GUI opens. Navigate to Batting tab.

### Step 2: Calibrate Release Point Box
Load a game, then:
1. Adjust X/Y/Width/Height to frame pitcher's release point
2. Enable "Show Detection Overlay" to see green box
3. Make sure box captures the exact moment ball leaves pitcher's hand

### Step 3: Set Difficulty
Select your game difficulty from the preset dropdown. This loads physics tuning for that difficulty.

### Step 4: Test Batting
1. Load a game and step into batter's box
2. Let bot swing at a few pitches
3. Watch detection overlay to see ball detection
4. Observe hit types:
   - **Grounders**: Increase vertical adjustment (move PCI up)
   - **Flyouts**: Decrease vertical adjustment (move PCI down)
   - **Line drives**: You found the sweet spot!

### Step 5: Calibrate Timing (Optional)
If swings are consistently early/late:
1. Adjust "Timing Offset" slider
2. Positive = later swing, Negative = earlier swing
3. Test 2-3 pitches and save when consistent

### Step 6: Enable Pitching
When ready to pitch:
1. Go to Pitching tab
2. Adjust motion speeds per pitch type if needed
3. In game, select pitch and wait for bot to wait for your aim
4. Use right stick to aim at target zone
5. Press pitch button to confirm
6. Bot executes pinpoint automatically

### Step 7: Enable Full Automation (Optional)
Toggle "Full Automation" in Bot tab to:
- Auto handle menu navigation
- Auto start new games in Mini Seasons
- Run completely hands-free

## Advanced Calibration

### Finding Your Vertical Offset
1. Load game, face fastball pitcher
2. Set vertical adjustment to 0
3. Take 3 swings at fastballs middle-middle
4. Note hit type pattern:
   - All grounders → decrease vertical adjustment to -20
   - All flyouts → increase vertical adjustment to +20
   - Mixed → you're close, fine-tune by ±5

### Per-Pitcher Profiles
Different pitchers throw at different speeds. You might need different settings:
- **Fast pitcher (95+ mph)**: May need earlier timing (-50ms)
- **Slow pitcher (<85 mph)**: May need later timing (+50ms)
- **Changeup specialist**: Adjust vertical adjustment +10 to -10 for each pitch type

Save different config files for different pitchers:
```bash
cp config.json config_fastball_pitcher.json
```

### Testing Game State Detection
The bot automatically detects when you're batting/pitching/fielding. To verify:
1. Enable overlay
2. Check console output for current game state
3. Should show "State: batting", "State: pitching", etc.

## Troubleshooting

### Hitting Grounders (or Flyouts)
The #1 issue in V1, fixed in V2:
1. **Increase vertical adjustment slider** if hitting grounders
2. **Decrease vertical adjustment slider** if hitting flyouts
3. Start with ±15 increments, test 3 swings, adjust accordingly
4. Target is "line drives" (middle of bat-to-ball contact)

### Ball Not Detecting
1. Verify release point box position (should frame pitcher's hand)
2. Check overlay to see green detection box
3. Increase box width/height if missing ball
4. Ensure capture is in RGB mode (not HDCP)

### Pinpoint Motion Not Working
1. Verify pitch button is correct (A button by default)
2. Check motion speed isn't too fast (try 0.10s as baseline)
3. Ensure right stick is centered before pitch starts
4. Try different pitch type—some patterns may need tweaking

### Timing Issues
1. Start with timing offset at 0
2. Test 3 pitches
3. If consistently early, increase offset (+50ms)
4. If consistently late, decrease offset (-50ms)
5. Fine-tune by 25ms increments

### Menu Navigation Not Working
When full automation is enabled:
1. Bot should auto-confirm lineups and prompts
2. If stuck, manually confirm and bot will continue
3. Check overlay for game state detection
4. May need manual intervention on first game of season

## Performance

- **CPU**: 30-50% (60 FPS capture + OpenCV)
- **Memory**: 100-150MB
- **Latency**: 30-50ms (2-3 frames)

**Tips:**
- Use 60 FPS instead of 120 for better CPU usage
- Keep release point box tight around pitcher
- Close unnecessary apps

## Configuration File

Settings auto-save to `config.json`:

```json
{
  "general": {
    "fps": 60,
    "overlay_enabled": true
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
      "height": 150
    }
  },
  "pitching": {
    "motion_speed_4seam": 0.08,
    "motion_speed_slider": 0.10,
    ...
  }
}
```

## Architecture

- **mlb_bot_v2.py**: Main engine with improved ball tracking and game state detection
- **gui_v2.py**: PyQt5 settings interface with difficulty presets
- **config_manager.py**: JSON configuration management

## Known Limitations

1. Game state detection is simplified (OCR/template matching could improve)
2. Baserunner tracking not implemented
3. Count-aware pitch selection not fully implemented
4. Opponent pitcher speed estimation is manual

## Future Enhancements

- [ ] Machine learning for pitch recognition
- [ ] Opponent scouting (pitch tendencies per count)
- [ ] Baserunner awareness
- [ ] Advanced game state detection
- [ ] Mobile app remote control
- [ ] Cloud save profiles
- [ ] Stat tracking and analytics

## Support

**Not working?** Check in order:
1. Release point box calibration (most common issue)
2. Vertical adjustment setting (grounders/flyouts fix)
3. Difficulty preset selection
4. Timing offset calibration

---

**Version:** 2.0  
**Last Updated:** February 2026  
**Status:** Ready for testing

Enjoy the improved bot! 🎮⚾
