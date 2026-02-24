# MLB The Show 25 Bot V2 - Quick Start

Get the improved bot running in 15 minutes.

## What's Different From V1?

**Fixed in V2:**
- ✅ Hitting grounders/flyouts (vertical PCI adjustment)
- ✅ Better ball tracking (quadratic trajectory)
- ✅ Difficulty presets (Minors through GOAT)
- ✅ 3-phase pitching (you aim, bot executes)
- ✅ Game state detection (auto menu navigation)
- ✅ Better swing type selection

## Installation (2 minutes)

```bash
pip install -r requirements.txt
python mlb_bot_v2.py
```

Settings GUI opens automatically.

## Quick Calibration (10 minutes)

### 1. Set Difficulty (30 seconds)
**Batting Tab** → Select your game difficulty from dropdown
- Minors, Rookie, All-Star (default), Hall of Fame, Legend, GOAT
- Each has physics tuning for that difficulty level

### 2. Calibrate Release Point Box (5 minutes)
Load a game, then:
1. **Batting Tab** → Adjust X, Y, Width, Height
2. Enable "Show Detection Overlay" 
3. Watch the **green box on detection window**
4. Move box to frame **pitcher's release point** (where ball leaves hand)
5. Make box **tight** (don't overscan)

**This is the critical step.** Get it right and everything else works.

### 3. Test Batting & Fix Grounders/Flyouts (5 minutes)
Load a game, step into batter's box, let bot swing at 3-4 fastballs:

**If hitting GROUNDERS:**
- Vertical Adjustment slider → move RIGHT (+20)
- Test 2 swings
- Still grounders? Move RIGHT again (+10)
- Target: Line drives

**If hitting FLYOUTS:**
- Vertical Adjustment slider → move LEFT (-20)
- Test 2 swings
- Still flyouts? Move LEFT again (-10)
- Target: Line drives

**If hitting LINE DRIVES:**
- 🎉 You're done with vertical adjustment!
- Save that setting

This is the KEY FIX from V1 → V2. The vertical adjustment slider fixes the grounders/flyouts problem.

## Testing Each Mode

### Batting (After calibration)
Swings should now connect consistently with line drives instead of grounders/flyouts.

### Pitching (3-Phase Workflow)
1. Press pitch button to select pitch
2. Bot waits for you to aim
3. Use **right stick to aim at target zone**
4. Press pitch button again to confirm
5. Bot executes pinpoint motion automatically

### Fielding
Automatic throw meter stopping + baserunning (if enabled in game settings).

## Common Issues

### Still hitting grounders after adjusting vertical slider?
- Try adjusting more aggressively (±30 instead of ±10)
- Verify release point box is correct
- Check you selected the right difficulty

### Ball not detecting?
- Release point box position is wrong
- Box should be **directly on pitcher's release point**
- Enable overlay and watch green box position
- Make it smaller if it's too big

### Pinpoint motion feels off?
- Each pitch has its own motion speed in Pitching tab
- Try changing motion speed (default 0.08-0.12 seconds)
- Slider pitches need slower motion (0.10-0.12)
- Fastballs can be faster (0.06-0.08)

### Game state not detected?
- Overlay should show current state (batting/pitching/fielding)
- If always "unknown", manual control is fine
- Still auto-swings/throws based on detecting ball on screen

## Next Steps

### Level 1: Basic Batting (Current)
- Release point box calibrated ✅
- Vertical adjustment tuned ✅
- Hitting line drives ✅

### Level 2: Add Timing (Optional)
If swings are consistently early/late:
1. Adjust **Timing Offset** slider
2. Test 2-3 pitches
3. +50ms = later swing
4. -50ms = earlier swing

### Level 3: Enable Pitching
Ready to pitch? Pitching tab is pre-configured. Just:
1. Select pitch
2. Aim with right stick
3. Confirm with pitch button
4. Let bot execute

### Level 4: Full Automation
When everything works:
1. **Bot Tab** → Enable "Full Automation"
2. Bot handles menus, starts new games automatically
3. Fully hands-free (if you want)

## Settings File

Auto-saves to `config.json`. You can:
- **Copy config to new file**: `cp config.json config_rookie.json`
- **Load different difficulty configs**: Manual load in future version
- **Share settings**: Send config.json to friends

## Help Checklist

Before asking for help, verify:
- [ ] Release point box frames pitcher's release point
- [ ] Detection overlay is enabled and shows green box
- [ ] Difficulty is set correctly
- [ ] You've tested 3+ swings with vertical adjustment

## Pro Tips

1. **Test against one pitcher first** - use Custom Practice
2. **Adjust vertical by 10-15% increments** - don't jump 50%
3. **Each pitcher might need different timing** - save separate configs
4. **Changeup pitchers are hard** - may need dynamic vertical adjustment
5. **Minors difficulty is great for learning** - slower pitches, easier to see

---

**You're ready!** 🎮⚾

Start with release point box calibration, then vertical adjustment. The rest flows naturally from there.

Questions? Check the README.md for detailed troubleshooting.
