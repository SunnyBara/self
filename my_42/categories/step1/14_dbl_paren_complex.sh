if (( a = 42 )); then
    echo assign_ok
fi

if [[ $a -eq 42 ]]; then
    echo var_check_ok
fi

if (( a == 42 )); then
    echo arith_check_ok
fi