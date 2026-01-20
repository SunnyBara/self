alias say_hi='echo hello'
say_hi
alias say_hi='echo hi'
say_hi
alias to_remove='echo'
unalias to_remove
to_remove "test" 2>/dev/null || echo "unalias_ok"
