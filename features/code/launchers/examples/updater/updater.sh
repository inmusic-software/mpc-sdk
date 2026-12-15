#!/bin/sh
# Restarts the unit in its updater (the loader), ready to be given new firmware.
#
# This is the command that the application itself uses to restart as the updater.

sync

exec reboot update
