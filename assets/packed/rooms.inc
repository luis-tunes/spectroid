STONE EQU 49152
B_STONE EQU 1
rooms:
 db 1
 dw 57476
 db 3
 dw 61080
 db 1
 dw 56064
 db 7
 dw 58323
 db 3
 dw 59582
 db 6
 dw 57121
 db 3
 dw 58368
 db 6
 dw 57515
 db 1
 dw 63828
 db 6
 dw 57385
 db 3
 dw 60715
 db 6
 dw 56848
 db 3
 dw 54306
 db 7
 dw 59061
 db 3
 dw 49664
 db 7
 dw 59236
 db 3
 dw 52611
 db 6
 dw 56572
 db 3
 dw 53745
 db 6
 dw 56985
 db 3
 dw 60350
 db 7
 dw 57914
 db 1
 dw 60192
 db 6
 dw 56138
 db 3
 dw 56426
 db 7
 dw 58886
 db 3
 dw 59194
 db 3
 dw 61298
 db 3
 dw 59969
 db 6
 dw 55982
 db 1
 dw 60985
 db 6
 dw 55663
 db 3
 dw 53181
 db 6
 dw 57771
 db 3
 dw 57894
 db 6
 dw 58136
 db 1
 dw 58424
 db 6
 dw 55500
 db 1
 dw 64478
 db 6
 dw 57897
 db 3
 dw 58799
 db 6
 dw 56711
 db 1
 dw 61754
 db 6
 dw 56429
 db 1
 dw 59321
 db 7
 dw 59582
 db 3
 dw 55925
 db 6
 dw 58020
 db 3
 dw 55406
 db 7
 dw 58523
 db 3
 dw 52032
 db 7
 dw 59410
 db 3
 dw 50266
 db 7
 dw 58710
 db 1
 dw 63175
 db 7
 dw 59747
 db 1
 dw 65087
 db 7
 dw 58121
 db 3
 dw 56922
 db 6
 dw 55336
 db 1
 dw 62474
 db 6
 dw 55824
 db 3
 dw 50859
 db 6
 dw 56284
 db 3
 dw 51447
 db 6
 dw 57254
 db 3
 dw 57413
 db 6
 dw 57644
 db 3
 dw 54863
 db 6
 dw 58237
names:
 db "   THE CLIFF    "
 db "    THE GATE    "
 db " KEEPER'S HOUSE "
 db "   THE STAIR    "
 db "  THE LANTERN   "
 db "  WEIGHT HOUSE  "
 db " WEIGHT LANDING "
 db "   GREAT COG    "
 db "   HOURGLASS    "
 db "    THE ROPE    "
 db "   WICKWORKS    "
 db "    THE LENS    "
 db " COUNTERWEIGHT  "
 db "    THE FALL    "
 db "  THE GALLERY   "
 db "   SALT TREE    "
 db "   TWO HANDS    "
 db "    THE BELL    "
 db "  SALT CHIMNEY  "
 db "   THE SKULL    "
 db "   PIPEWORKS    "
 db "  SCREW PRESS   "
 db "  THE TURBINE   "
 db "   GLASSWORKS   "
 db "  THE FURNACE   "
 db "    THE RIBS    "
 db "  OIL CISTERN   "
 db "   PITCH DARK   "
 db "    NO FLOOR    "
 db "   MANY EYES    "
 db "    THE NEST    "
 db "   THE BOTTOM   "
 db "     NADIR      "
 db "   THE HEART    "
 db "  THE SUNDIAL   "
themes: db 0,0,0,0,0,0,4,4,4,4,4,4,4,5,5,5,5,5,5,5,6,6,6,6,6,6,6,7,7,7,7,8,8,8,4
zones:
 db 5,65,0,B_WATCH
 dw T_WATCH
 db 103,9
 db 4,68,1,B_SALT
 dw T_SALT
 db 0,0
 db 3,66,1,B_PRESS
 dw T_PRESS
 db 0,0
 db 5,67,1,B_WATCH
 dw T_WATCH
 db 0,0
 db 1,67,0,B_PENDULUM
 dw T_PENDULUM
 db 0,0
 db 4,69,0,B_SALT
 dw T_SALT
 db 0,0
 db 3,66,0,B_PRESS
 dw T_PRESS
 db 0,0
 db 2,68,0,B_PITCH
 dw T_PITCH
 db 0,0
 db 0,1,0,B_SLEEPER
 dw T_SLEEPER
 db 0,0
 db 5,65,0,B_WIND
 dw T_WIND
 db 0,0
SHOT EQU 39
ROOMS EQU 35
BOXW EQU 3
BOXH EQU 1
M_SNUFF EQU 35
M_K0 EQU 36
M_T1 EQU 37
M_FURNACE EQU 38
M_LAMP EQU 39
M_HOUSE EQU 40
M_RISE EQU 41
M_DIM EQU 42
M_CHOIR EQU 43
M_FALENA2 EQU 44
M_HATCH EQU 45
M_T7 EQU 46
M_CRUST EQU 47
M_R8 EQU 48
M_FALENA EQU 49
M_WICK EQU 50
M_K12 EQU 51
M_FLED EQU 52
M_SALT EQU 53
M_K15 EQU 54
M_V16 EQU 55
M_T19 EQU 56
M_K20 EQU 57
M_D23 EQU 58
M_T25 EQU 59
M_T26 EQU 60
M_K28 EQU 61
M_FIRST EQU 62
ASKS EQU 33
ASKX EQU 17
ASKY EQU 14
DIAL EQU 34
GREAT EQU 4
DEEP EQU 31
FIRSTUP EQU 30
FLIGHT EQU 11
WICKS EQU 10
ROPES EQU 9
DROPS EQU 12
HAVEN EQU 13
