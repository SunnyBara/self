a=0
while [[ $a -ne 3 ]]; do
    echo $a
    (( a = $a + 1 ))
done

until [[ $a -eq 0 ]]; do
    echo $a
    (( a = $a - 1 ))
done
