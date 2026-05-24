#!/usr/bin/env bash
# install.sh — installs Date Calculator on the local machine
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Installing Date Calculator..."

# Ensure python3-gi (PyGObject) is available
if ! python3 -c "import gi" 2>/dev/null; then
  echo "Installing python3-gi..."
  sudo apt-get install -y python3-gi python3-gi-cairo gir1.2-gtk-4.0
fi

# Install the main script
sudo install -m 755 "$SCRIPT_DIR/date_calculator.py" /usr/local/bin/date-calculator

# Install .desktop file
sudo install -m 644 "$SCRIPT_DIR/date-calculator.desktop" \
  /usr/share/applications/date-calculator.desktop

# Refresh desktop database
update-desktop-database ~/.local/share/applications 2>/dev/null || true

echo "Done! Launch 'Date Calculator' from your app menu, or run: date-calculator"
