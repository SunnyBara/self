echo input > in.txt
cat < in.txt
ls non_existent 2>&1 > /dev/null
rm in.txt
