goals:
 db 39,4
 db 40,2
 db 48,8
 db 47,7
 db 50,10
 db 49,11
 db 52,13
 db 53,14
 db 55,16
 db 43,17
 db 38,24
 db 58,23
 db 155,8
 db 35,30
 db 44,11
 db 31,6
 db 62,32
 db 41,33
 db 255,4
hints:
 db 0,0,0,39
 dw say0
 db 1,0,1,39
 dw say1
 db 2,0,39,40
 dw say2
 db 5,0,5,6
 dw say3
 db 6,8,35,44
 dw say4
 db 7,4,7,47
 dw say5
 db 13,16,13,17
 dw say6
 db 28,8,28,44
 dw say7
 db 11,8,35,44
 dw say8
 db 32,0,41,63
 dw say9
 db 32,8,32,62
 dw say10
 db 33,8,33,41
 dw say11
 db 33,0,41,63
 dw say9
 db 5,0,41,63
 dw say12
 db 4,8,41,63
 dw say13
 db 255
say0:
 db "MOVE O P  JUMP M",0
say1:
 db "   MAP: ENTER   ",0
say2:
 db "HOLD Q AND SPACE",0
say3:
 db "STEP ON THE LIFT",0
say4:
 db "FALENA HOLDS IT ",0
say5:
 db "BREAK IT: HOLD G",0
say6:
 db "HOT AIR: HOLD M ",0
say7:
 db "LAMP OUT: KEY F ",0
say8:
 db "  BURN A LAMP   ",1
 db "THEN HIDE YOURS ",0
say9:
 db "BACK TO THE LIFT",0
say10:
 db "DARK SHOWS STEPS",0
say11:
 db "    IT ASKS     ",0
say12:
 db " TO THE LANTERN ",0
say13:
 db "ONLY YOURS BURNS",0
kept:
 db 36,0,35
 db 51,12,12
 db 54,15,15
 db 57,20,20
 db 61,28,28
 db 255
