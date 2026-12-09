#!/usr/bin/env bash
# Kept for older instructions: runs build.sh with the English notes.
# See README.md. Example: bash trident-formbot-offline.sh --lang fr
exec bash "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/build.sh" "$@"
