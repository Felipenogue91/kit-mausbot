#!/bin/bash
set -euo pipefail
grep -qi wsl2 /proc/sys/kernel/osrelease
cd /root/lab
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y ansible-core python3-apt
ansible-playbook --version
for round in 1 2; do
  ansible-playbook -i localhost, base.yml | tee "/root/rodada-$round.log"
done
grep -Eq 'localhost +: .*changed=0 +unreachable=0 +failed=0' /root/rodada-2.log
