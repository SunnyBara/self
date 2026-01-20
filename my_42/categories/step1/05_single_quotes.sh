echo 'test $VAR'
echo '  # pas un commentaire'
echo ''
echo 'a' 'b''c'
echo foo'bar'baz
echo 'foo''bar'baz
echo '* $ ? | ;'
echo '$(not var)'
echo '$NOTVAR'
for i in 'a b' 'c d'; do echo "$i"; done
echo '"'
