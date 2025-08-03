#!/usr/bin/env python3

import os
import json
import vdf
from datetime import datetime
import sys

# Constants
STEAM_DIR = os.path.expanduser("~/.local/share/Steam")
COMPATDATA_DIR = os.path.join(STEAM_DIR, "steamapps/compatdata")
USERDATA_DIR = os.path.join(STEAM_DIR, "userdata")

def find_shortcuts_vdf():
    """Find the shortcuts.vdf file"""
    for userid in os.listdir(USERDATA_DIR):
        vdf_path = os.path.join(USERDATA_DIR, userid, "config/shortcuts.vdf")
        if os.path.exists(vdf_path):
            return vdf_path
    return None

def get_directory_size(path):
    """Get directory size, handling broken symlinks"""
    total = 0
    for dirpath, dirnames, filenames in os.walk(path):
        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            try:
                if os.path.exists(filepath):  # Skip broken symlinks
                    total += os.path.getsize(filepath)
            except:
                pass
    return total

def update_prefix_info():
    """Update game info in each prefix directory"""
    # Parse non-Steam games
    non_steam_games = {}
    vdf_path = find_shortcuts_vdf()
    if vdf_path:
        try:
            with open(vdf_path, 'rb') as f:
                shortcuts = vdf.binary_load(f)
                for shortcut in shortcuts.get('shortcuts', {}).values():
                    appid = shortcut.get('appid', 0)
                    # Convert signed to unsigned 32-bit integer
                    if appid < 0:
                        appid = appid + 2**32
                    app_name = shortcut.get('AppName', 'Unknown')
                    non_steam_games[str(appid)] = app_name
        except Exception as e:
            print(f"Error parsing shortcuts.vdf: {e}")
    
    # Get Steam games from manifests
    steam_games = {}
    manifest_dir = os.path.join(STEAM_DIR, "steamapps")
    for manifest in os.listdir(manifest_dir):
        if manifest.startswith("appmanifest_") and manifest.endswith(".acf"):
            appid = manifest[12:-4]
            manifest_path = os.path.join(manifest_dir, manifest)
            try:
                with open(manifest_path, 'r') as f:
                    data = vdf.load(f)
                    game_name = data.get('AppState', {}).get('name', 'Unknown')
                    steam_games[appid] = game_name
            except:
                pass
    
    # Update prefix directories
    updated = 0
    for prefix_dir in os.listdir(COMPATDATA_DIR):
        if prefix_dir.startswith('.'):  # Skip hidden directories
            continue
            
        prefix_path = os.path.join(COMPATDATA_DIR, prefix_dir)
        if not os.path.isdir(prefix_path):
            continue
        
        game_name = None
        game_type = None
        
        # Check if it's a known game
        if prefix_dir in non_steam_games:
            game_name = non_steam_games[prefix_dir]
            game_type = "non-steam"
        elif prefix_dir in steam_games:
            game_name = steam_games[prefix_dir]
            game_type = "steam"
        
        if game_name:
            # Write game info file
            info_file = os.path.join(prefix_path, ".game_info")
            with open(info_file, 'w') as f:
                json.dump({
                    "name": game_name,
                    "type": game_type,
                    "prefix_id": prefix_dir,
                    "last_updated": datetime.now().isoformat()
                }, f, indent=2)
            updated += 1
    
    print(f"Updated {updated} game prefixes")
    return updated

def show_games():
    """Display all games and their prefixes"""
    games = []
    
    for prefix_dir in os.listdir(COMPATDATA_DIR):
        if prefix_dir.startswith('.'):  # Skip hidden directories
            continue
            
        prefix_path = os.path.join(COMPATDATA_DIR, prefix_dir)
        if not os.path.isdir(prefix_path):
            continue
            
        info_file = os.path.join(prefix_path, ".game_info")
        
        # Get directory size
        size_bytes = get_directory_size(prefix_path)
        size_mb = size_bytes / (1024 * 1024)
        
        if os.path.exists(info_file):
            with open(info_file, 'r') as f:
                info = json.load(f)
                games.append({
                    "prefix_id": prefix_dir,
                    "name": info["name"],
                    "type": info["type"],
                    "size_mb": size_mb
                })
        else:
            # Unknown prefix - try to get last modified time
            mtime = os.path.getmtime(prefix_path)
            last_used = datetime.fromtimestamp(mtime).strftime('%Y-%m-%d')
            
            games.append({
                "prefix_id": prefix_dir,
                "name": f"Unknown (last used: {last_used})",
                "type": "unknown",
                "size_mb": size_mb
            })
    
    # Sort by type and name
    games.sort(key=lambda x: (x["type"], x["name"]))
    
    print("\nSteam Game Prefixes")
    print("===================")
    print(f"{'Prefix ID':<15} {'Game Name':<50} {'Type':<10} {'Size':<10}")
    print("-" * 90)
    
    total_size = 0
    for game in games:
        total_size += game["size_mb"]
        print(f"{game['prefix_id']:<15} {game['name'][:49]:<50} {game['type']:<10} {game['size_mb']:.1f} MB")
    
    print("-" * 90)
    print(f"Total: {len(games)} prefixes, {total_size:.1f} MB ({total_size/1024:.1f} GB)")
    
    # Show unknown prefixes that could be deleted
    unknown = [g for g in games if g["type"] == "unknown"]
    if unknown:
        print(f"\nUnknown prefixes (potentially safe to delete): {len(unknown)}")
        potential_savings = sum(g["size_mb"] for g in unknown)
        print(f"Potential space savings: {potential_savings:.1f} MB")

def setup_auto_update():
    """Setup automatic updating using systemd"""
    service_content = f"""[Unit]
Description=Steam Prefix Tracker Updater
After=network.target

[Service]
Type=oneshot
ExecStart=/home/{os.environ.get('USER', 'YOUR_USERNAME')}/.local/bin/steam-prefix-tracker update
StandardOutput=journal
StandardError=journal
"""

    path_content = f"""[Unit]
Description=Watch for Steam shortcuts.vdf changes
After=network.target

[Path]
PathModified=/home/{os.environ.get('USER', 'YOUR_USERNAME')}/.local/share/Steam/userdata/*/config/shortcuts.vdf
Unit=steam-prefix-tracker.service

[Install]
WantedBy=default.target
"""

    print("\nTo enable automatic tracking, create these systemd user units:")
    print("\n1. Create ~/.config/systemd/user/steam-prefix-tracker.service:")
    print(service_content)
    print("\n2. Create ~/.config/systemd/user/steam-prefix-tracker.path:")
    print(path_content)
    print("\n3. Enable with:")
    print("   systemctl --user daemon-reload")
    print("   systemctl --user enable --now steam-prefix-tracker.path")

def main():
    if len(sys.argv) > 1:
        if sys.argv[1] == "update":
            update_prefix_info()
        elif sys.argv[1] == "show":
            show_games()
        elif sys.argv[1] == "setup":
            setup_auto_update()
        else:
            print("Usage: steam-prefix-tracker [update|show|setup]")
            print("")
            print("Commands:")
            print("  update  - Update game info for all prefixes")
            print("  show    - Display all games and their prefixes")
            print("  setup   - Show instructions for automatic tracking")
    else:
        # Default: update then show
        update_prefix_info()
        show_games()

if __name__ == "__main__":
    main()