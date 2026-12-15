#!/bin/sh
# Run when MPC is a 64-bit standalone build ("file64").
# The working directory is the launcher's folder, not this bin folder.
echo "$(date): run as a 64-bit standalone build ("file64") on $(uname -m)" >> report.log 2>/dev/null
exit 0
