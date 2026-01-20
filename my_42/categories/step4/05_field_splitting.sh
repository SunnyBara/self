VAR="a b c"
for i in $VAR; do echo $i; done

IFS=":"
DATA="root:x:0:0"
for item in $DATA; do echo $item; done

IFS=""
VAR="no splitting"
for i in $VAR; do echo $i; done
