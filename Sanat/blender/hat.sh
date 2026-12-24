#!/bin/zsh
# bir karakterin butun hatti: ./hat.sh <ad> [kafa|govde|rig]
cd "$(dirname $0)"; a=$1; L=/tmp/hat_$a.log; [ -n "$HATLOG" ] && L=$HATLOG/hat_$a.log; : > $L
f() { ../bl.sh kisi.py $a $1 $2 2>&1 | grep -v "render  " | sed "s/^/$1 /" >> $L; }
if [ -z "$2" ]; then f high; f agiz; f kafa & f govde & wait; f rig poz
else [ "$2" != rig ] && f $2; f rig poz; fi
echo "BITTI $a" >> $L; tail -30 $L
