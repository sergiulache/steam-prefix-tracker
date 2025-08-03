#!/bin/bash

# Steam Prefix tracker installation script

set -e

echo "Steam Prefix tracker installer"
echo "=============================="

# Check if running on Linux
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo "Error: This script is designed for Linux systems only."
    exit 1
fi

# Get username
USERNAME=${USER:-$(whoami)}
echo "Installing for user: $USERNAME"

# Check if Steam is installed
STEAM_DIR="$HOME/.local/share/Steam"
if [ ! -d "$STEAM_DIR" ]; then
    echo "Error: Steam directory not found at $STEAM_DIR"
    echo "Please make sure Steam is installed in the default location."
    exit 1
fi

echo ""
echo "Step 1: Creating Python virtual environment..."
VENV_PATH="$STEAM_DIR/steamapps/compatdata/.tracker-venv"
if [ ! -d "$VENV_PATH" ]; then
    python3 -m venv "$VENV_PATH"
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

echo ""
echo "Step 2: Installing Python dependencies..."
"$VENV_PATH/bin/pip" install --quiet --upgrade pip
"$VENV_PATH/bin/pip" install --quiet vdf
echo "✓ Dependencies installed"

echo ""
echo "Step 3: Installing steam-prefix-tracker script..."
mkdir -p "$HOME/.local/bin"

# Copy script and update shebang
cp steam-prefix-tracker.py "$HOME/.local/bin/steam-prefix-tracker"
sed -i "1s|.*|#!$VENV_PATH/bin/python3|" "$HOME/.local/bin/steam-prefix-tracker"
chmod +x "$HOME/.local/bin/steam-prefix-tracker"
echo "✓ Script installed to ~/.local/bin/steam-prefix-tracker"

echo ""
echo "Step 4: Setting up systemd service (optional)..."
read -p "Do you want to enable automatic tracking? (y/N) " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    mkdir -p "$HOME/.config/systemd/user"
    
    # Install service files with correct username
    sed "s/YOUR_USERNAME/$USERNAME/g" systemd/steam-prefix-tracker.service > "$HOME/.config/systemd/user/steam-prefix-tracker.service"
    sed "s/YOUR_USERNAME/$USERNAME/g" systemd/steam-prefix-tracker.path > "$HOME/.config/systemd/user/steam-prefix-tracker.path"
    
    # Enable systemd service
    systemctl --user daemon-reload
    systemctl --user enable steam-prefix-tracker.path
    systemctl --user start steam-prefix-tracker.path
    
    echo "✓ Automatic tracking enabled"
    echo ""
    echo "You can check the status with:"
    echo "  systemctl --user status steam-prefix-tracker.path"
else
    echo "✓ Skipped automatic tracking setup"
fi

echo ""
echo "Installation complete!"
echo ""
echo "Usage:"
echo "  steam-prefix-tracker         - Update and show all game prefixes"
echo "  steam-prefix-tracker show    - Just show current mappings"
echo "  steam-prefix-tracker update  - Just update mappings"
echo ""

# Test the installation
echo "Running initial scan..."
"$HOME/.local/bin/steam-prefix-tracker" update