a=foo
b=bar
if [[ $a == foo ]]; then
    echo var_a_ok
fi

if [[ $b != $a ]]; then
    echo var_cmp_ok
fi