true && echo AND_OK
false && echo NON
false || echo OR_OK
true || echo NON
(false || (true || false)) && echo Ok 
