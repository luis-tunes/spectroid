TALL EQU 20
STARTY EQU 52
STONE EQU 50934
B_STONE EQU 6
STORY EQU 1
rooms:
 db 1
 dw 60612
 db 1
 dw 59767
 db 1
 dw 59670
 db 1
 dw 57107
 db 1
 dw 60368
 db 1
 dw 55543
 db 1
 dw 60605
 db 1
 dw 59163
 db 1
 dw 53114
 db 1
 dw 56035
 db 1
 dw 59572
 db 1
 dw 58186
 db 1
 dw 57518
 db 1
 dw 56514
 db 1
 dw 60435
 db 1
 dw 55708
 db 1
 dw 60300
 db 1
 dw 58941
 db 1
 dw 57653
 db 1
 dw 56197
 db 1
 dw 56813
 db 1
 dw 54145
 db 1
 dw 51564
 db 1
 dw 56961
 db 1
 dw 54866
 db 1
 dw 55037
 db 1
 dw 51257
 db 1
 dw 52892
 db 1
 dw 56357
 db 1
 dw 55872
 db 1
 dw 60598
 db 1
 dw 57245
 db 1
 dw 60567
 db 1
 dw 58448
 db 1
 dw 58820
 db 1
 dw 59473
 db 1
 dw 55207
 db 1
 dw 56664
 db 1
 dw 60591
 db 1
 dw 58053
 db 1
 dw 60049
 db 1
 dw 58699
 db 1
 dw 59957
 db 1
 dw 55376
 db 1
 dw 54691
 db 1
 dw 54513
 db 1
 dw 53752
 db 1
 dw 59057
 db 1
 dw 52655
 db 1
 dw 54333
 db 1
 dw 52412
 db 1
 dw 57382
 db 1
 dw 52164
 db 1
 dw 58318
 db 1
 dw 53330
 db 1
 dw 59268
 db 1
 dw 51865
 db 1
 dw 53957
 db 1
 dw 53543
 db 1
 dw 57920
 db 1
 dw 60537
 db 1
 dw 59863
 db 1
 dw 57787
 db 1
 dw 59371
 db 1
 dw 50664
 db 1
 dw 58577
 db 1
 dw 60489
 db 1
 dw 60227
 db 1
 dw 60584
 db 1
 dw 60141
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
 db 4,68,0,B_SALT
 dw T_SALT
 db 0,0
 db 3,66,0,B_PRESS
 dw T_PRESS
 db 0,0
 db 5,67,0,B_WATCH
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
NADIR EQU 32
TOP1 EQU 5
TOP2 EQU 2
TOP3 EQU 3
HAVEN EQU 13
