#!/bin/bash
set -euo pipefail
grep -qi wsl2 /proc/sys/kernel/osrelease
test "$(id -u)" = 0
test -d /run/systemd/system || { echo 'Ative systemd e reinicie a distro.'; exit 1; }
cd /root/lab
id lab >/dev/null 2>&1 || useradd -m -s /bin/bash lab
install -m 644 pulso.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now pulso.service
systemctl is-active pulso.service
tail /var/log/pulso.log
