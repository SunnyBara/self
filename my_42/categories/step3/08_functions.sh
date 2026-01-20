my_func() { echo "args: $1 $2"; }
my_func A B
#f() { echo "file"; } > f.txt; f; cat f.txt; rm f.txt
f1() { f2() { echo "deep"; }; f2; }; f1
