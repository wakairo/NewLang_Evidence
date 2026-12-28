#!/bin/bash
W=/mnt/project-files/v2568-20/work; for x in 1g 2b 2g 3b 3g 4b 4g 5b 5g 6b 6g 7b 7g 8b 8g; do mkdir -p /tmp/.k/run/$x; cp $W/items/$x/* /tmp/.k/run/$x; (cd /tmp/.k/run/$x; timeout 900 /home/user/l1/c/prove-all > /tmp/.k/run/$x.prove 2>&1; echo "exit $?" >> /tmp/.k/run/$x.prove; cp /tmp/.k/run/$x.prove $W/mech/); done; touch $W/mech/done
