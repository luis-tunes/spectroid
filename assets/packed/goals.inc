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
 db 6,0,44,31
 dw say3
 db 7,4,7,47
 dw say4
 db 10,4,10,50
 dw say5
 db 14,4,14,53
 dw say4
 db 13,16,13,17
 dw say6
 db 14,16,14,17
 dw say6
 db 21,16,38,22
 dw say6
 db 24,4,24,38
 dw say5
 db 28,8,28,44
 dw say7
 db 33,8,33,41
 dw say8
 db 255
say0: db "MOVE A D  JUMP K",0
say1: db "   MAP: ENTER   ",0
say2: db "HOLD W, SHOOT: J",0
say3: db "STEP ON THE LIFT",0
say4: db "BREAK IT: HOLD U",0
say5: db "BURN THE WICK: U",0
say6: db "HOT AIR: HOLD K ",0
say7: db "LAMP OUT: KEY P ",0
say8: db "ANSWER IT: KEY P",0
kept:
 db 36,0,35
 db 51,12,12
 db 54,15,15
 db 57,20,20
 db 61,28,28
 db 255
