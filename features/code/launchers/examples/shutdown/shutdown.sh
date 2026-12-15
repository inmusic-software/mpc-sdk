#!/bin/sh
# Shuts the unit down.
#
# MPC runs a launcher in a systemd unit of its own, not inside the MPC application, so this
# script carries on while the shutdown stops the application.

# Anything still to be written to a drive goes there first
sync

exec poweroff
