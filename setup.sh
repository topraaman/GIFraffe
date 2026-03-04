#!/bin/bash
# GIFraffe - One-time setup script

echo "GIFraffe Setup"
echo "=============="
echo ""

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/GIFraffe.app/Contents/Resources/gif-env"

# Check for Homebrew
if ! command -v brew &>/dev/null; then
    echo "Homebrew not found. Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi

# Check for Python 3
if ! command -v python3 &>/dev/null; then
    echo "Python 3 not found. Installing..."
    brew install python
fi

# Check for FFmpeg
if ! command -v ffmpeg &>/dev/null; then
    echo "FFmpeg not found. Installing..."
    brew install ffmpeg
fi

echo ""
echo "Creating virtual environment inside GIFraffe.app..."
python3 -m venv "$VENV_DIR"
"$VENV_DIR/bin/pip" install --upgrade pip --quiet
"$VENV_DIR/bin/pip" install opencv-python pillow numpy

echo ""
echo "Setup complete!"
echo ""
echo "Double-click GIFraffe.app to launch."
