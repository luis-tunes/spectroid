regions:
 db "   THE WATCH    "
 db "   OVERGROWTH   "
 db "  THE FOUNDRY   "
 db "    THE DEEP    "
 db "    PENDULUM    "
 db "      SALT      "
 db "   THE PRESS    "
 db "     PITCH      "
 db "     NADIR      "
 db "   THE WATCH    "
plan:
 dw 22691
 db 8
 dw 22695
 db 12
 dw 22699
 db 30
 dw 22703
 db 5
 dw 22639
 db 2
 dw 22763
 db 3
 dw 22827
 db 27
 dw 22831
 db 14
 dw 22835
 db 12
 dw 22891
 db 11
 dw 22895
 db 29
 dw 22899
 db 14
 dw 22955
 db 3
 dw 23019
 db 31
 dw 23015
 db 14
 dw 23011
 db 9
 dw 22947
 db 2
 dw 23079
 db 13
 dw 23083
 db 29
 dw 23075
 db 8
 dw 23087
 db 28
 dw 23091
 db 13
 dw 23027
 db 7
 dw 23023
 db 12
 dw 23095
 db 5
 dw 22963
 db 3
 dw 23031
 db 3
 dw 22839
 db 6
 dw 22903
 db 23
 dw 22967
 db 11
 dw 22971
 db 4
 dw 23147
 db 24
 dw 23151
 db 12
 dw 23155
 db 4
 dw 22951
 db 0
vials: db 37,46,56,59,60
VIALS EQU 5
keepers: db 36,51,54,57,61
KEEPERS EQU 5
climb: db 30,28,20,24,17,15,12,8,6
CLIMB EQU 8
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
