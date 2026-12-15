#!/bin/sh
# Run when MPC is a 32-bit standalone build ("file32").
# The working directory is the launcher's folder, not this bin folder.
echo "$(date): run as a 32-bit standalone build ("file32") on $(uname -m)" >> report.log 2>/dev/null
exit 0
