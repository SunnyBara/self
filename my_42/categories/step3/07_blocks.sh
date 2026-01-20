{ echo a; echo b; }
{ var_in_block=ok; }; echo $var_in_block
{ echo line1; echo line2; } > output.txt; cat output.txt; rm output.txt
