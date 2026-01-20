echo "hello world" | tr ' ' '_' | tr 'a-z' 'A-Z'
true && echo "AND_OK"
false || echo "OR_OK"
! false && echo "NOT_OK"
