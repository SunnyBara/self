echo initial > file.txt
cat < file.txt
echo appended >> file.txt
cat file.txt
echo to_file > tmp.txt; echo to_stdout
rm file.txt tmp.txt
