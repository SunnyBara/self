A=1; unset A; echo $A
f() { echo 1; }; f; unset -f f; f
B=2; C=$B; unset B; echo $C$B