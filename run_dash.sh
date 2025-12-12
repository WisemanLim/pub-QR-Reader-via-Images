#!/bin/bash
# Dash 앱 실행 스크립트 (macOS용)

# Apple Silicon Mac (M1/M2)
if [ -d "/opt/homebrew" ]; then
    export DYLD_LIBRARY_PATH="/opt/homebrew/lib:$DYLD_LIBRARY_PATH"
    export DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:$DYLD_FALLBACK_LIBRARY_PATH"
# Intel Mac
elif [ -d "/usr/local" ]; then
    export DYLD_LIBRARY_PATH="/usr/local/lib:$DYLD_LIBRARY_PATH"
    export DYLD_FALLBACK_LIBRARY_PATH="/usr/local/lib:$DYLD_FALLBACK_LIBRARY_PATH"
fi

# Dash 실행
PORT=${PORT:-8050}
python src/gui/dash_app.py

