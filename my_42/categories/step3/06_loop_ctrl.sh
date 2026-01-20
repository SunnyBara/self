for i in 1 2 3; do
    if [ $i -eq 2 ]; then continue; fi
    echo $i
done
for i in a b; do
    for j in 1 2; do
        echo $j; break
    done
done
