# Steam Prefix Tracker

Got trouble figuring out which compatdata folder belongs to which game? This is a tool to automatically track and identify Steam Proton prefixes for non-Steam games. 

## Features

- Automatically identifies Steam and non-Steam games
- Parses Steam's shortcuts.vdf to map non-Steam games to their prefixes
- Shows disk usage for each prefix
- Identifies unknown prefixes that can potentially be deleted
- Optional automatic tracking with systemd
- Stores game information in `.game_info` files within each prefix

## How it Works

The tracker:
1. Reads Steam's `shortcuts.vdf` file to get all non-Steam games and their AppIDs
2. Reads Steam's app manifests to identify Steam games
3. Maps AppIDs to compatdata folders
4. Stores game information in each prefix directory for quick access

## Requirements

- Python 3.6+
- Steam installed in the default location (`~/.local/share/Steam`)
- Python `vdf` library for parsing Valve's file formats

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/sergiulache/steam-prefix-tracker.git
cd steam-prefix-tracker
```

### 2. Set Up Python Virtual Environment

```bash
# Create virtual environment in Steam's compatdata directory
python3 -m venv ~/.local/share/Steam/steamapps/compatdata/.tracker-venv

# Install required library
~/.local/share/Steam/steamapps/compatdata/.tracker-venv/bin/pip install vdf
```

### 3. Install the Script

```bash
# Copy the script to local bin
cp steam-prefix-tracker.py ~/.local/bin/steam-prefix-tracker
chmod +x ~/.local/bin/steam-prefix-tracker

# Update the shebang line to use the virtual environment
sed -i '1s|.*|#!/home/'$USER'/.local/share/Steam/steamapps/compatdata/.tracker-venv/bin/python3|' ~/.local/bin/steam-prefix-tracker
```

## Usage

### Basic Commands

```bash
# Update game mappings and show all prefixes
steam-prefix-tracker

# Just show current mappings
steam-prefix-tracker show

# Just update mappings (silent)
steam-prefix-tracker update

# Show setup instructions for automatic tracking
steam-prefix-tracker setup
```

### Example Output

```
Steam Game Prefixes
===================
Prefix ID       Game Name                                          Type       Size      
------------------------------------------------------------------------------------------
3458566330      Game-name-example1                                 non-steam  836.6 MB
3559858167      Game-name-example2                                 non-steam  891.0 MB
2317700652      Game-name-example3                                 non-steam  874.0 MB
1887720         Proton 7.0                                         steam      188.7 MB
2805730         Proton 9.0                                         steam      781.5 MB
------------------------------------------------------------------------------------------
Total: 5 prefixes, 3572.2 MB (3.5 GB)

Unknown prefixes (potentially safe to delete): 2
Potential space savings: 1634.0 MB
```

## Automatic Tracking with systemd (Optional)

To automatically update game mappings whenever you add/remove/rename games:

### 1. Create systemd Service Files

Create `~/.config/systemd/user/steam-prefix-tracker.service`:

```ini
[Unit]
Description=Steam Prefix Tracker Updater
After=network.target

[Service]
Type=oneshot
ExecStart=/home/YOUR_USERNAME/.local/bin/steam-prefix-tracker update
StandardOutput=journal
StandardError=journal
```

Create `~/.config/systemd/user/steam-prefix-tracker.path`:

```ini
[Unit]
Description=Watch for Steam shortcuts.vdf changes
After=network.target

[Path]
PathModified=/home/YOUR_USERNAME/.local/share/Steam/userdata/*/config/shortcuts.vdf
Unit=steam-prefix-tracker.service

[Install]
WantedBy=default.target
```

> Don't forget to updated YOUR_USERNAME in both files!

### 2. Enable Automatic Tracking

```bash
# Reload systemd
systemctl --user daemon-reload

# Enable and start the path watcher
systemctl --user enable --now steam-prefix-tracker.path

# Check status
systemctl --user status steam-prefix-tracker.path
```

## How Game Detection Works

### Steam Games
- AppID matches the prefix folder name directly
- Game name is read from Steam's appmanifest files

### Non-Steam Games
- Steam generates random AppIDs for non-Steam shortcuts
- These AppIDs are stored in `shortcuts.vdf` as signed 32-bit integers
- The script converts them to unsigned integers to match folder names
- Game names are taken from the shortcut's AppName field

## Troubleshooting

### Script can't find games
- Make sure Steam is installed in the default location
- Check that `shortcuts.vdf` exists in your userdata folder
- Verify the virtual environment is set up correctly
- Make sure you ran the non-Steam games at least once so the prefixes are actually created

### Unknown prefixes
- These are usually from deleted games or games that were never in shortcuts.vdf
- Check the "last used" date to help identify them
- You can safely delete prefixes marked as "unknown" if you don't recognize them

### Automatic tracking not working
- Check systemd service status: `systemctl --user status steam-prefix-tracker.path`
- Look at logs: `journalctl --user -u steam-prefix-tracker.service`
- Make sure the path in the .path file matches your shortcuts.vdf location

## Contributing

Feel free to open issues or submit pull requests if you find bugs or have feature suggestions!

## License

MIT License - see LICENSE file for details
