#!/bin/bash
cd "$(dirname "$0")"
HTML_URL="file://$(pwd)/dist/Vondera_Companion.html"
if [ -d "/Applications/Google Chrome.app" ]; then
  open -na "Google Chrome" --args --app="$HTML_URL" --window-size=475,700
elif [ -d "/Applications/Microsoft Edge.app" ]; then
  open -na "Microsoft Edge" --args --app="$HTML_URL" --window-size=475,700
else
  open "dist/Vondera_Companion.html"
fi
