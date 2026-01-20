if false; then echo 1; elif true; then echo elif_ok; fi
if true; then if false; then echo 2; else echo nested_ok; fi; fi
