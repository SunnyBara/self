echo stdin_test > input.txt
cat <& 0 < input.txt
rm input.txt
