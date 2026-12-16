#!/bin/bash
set -eu
exec flock -n -E 0 "$HOME/.kit-mausbot.lock" /opt/OpenMausBot/openmausbot
