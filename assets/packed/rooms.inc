STONE EQU 52328
B_STONE EQU 6
rooms:
 db 1
 dw 50564
 db 3
 dw 54717
 db 1
 dw 49152
 db 3
 dw 55358
 db 3
 dw 53743
 db 3
 dw 58790
 db 3
 dw 51716
 db 3
 dw 59184
 db 1
 dw 56927
 db 3
 dw 59054
 db 3
 dw 54130
 db 3
 dw 58653
 db 1
 dw 62864
 db 3
 dw 56461
 db 1
 dw 58809
 db 3
 dw 56636
 db 1
 dw 61169
 db 3
 dw 58234
 db 1
 dw 62303
 db 3
 dw 58376
 db 3
 dw 52563
 db 3
 dw 54495
 db 1
 dw 53280
 db 3
 dw 57945
 db 1
 dw 64984
 db 3
 dw 56108
 db 3
 dw 53355
 db 3
 dw 55151
 db 3
 dw 52147
 db 3
 dw 56978
 db 1
 dw 54073
 db 3
 dw 57472
 db 1
 dw 61739
 db 3
 dw 59566
 db 3
 dw 51242
 db 3
 dw 59811
 db 1
 dw 51512
 db 3
 dw 57309
 db 1
 dw 58200
 db 3
 dw 59440
 db 3
 dw 52960
 db 3
 dw 58516
 db 1
 dw 54842
 db 3
 dw 58091
 db 1
 dw 52409
 db 3
 dw 56810
 db 1
 dw 64483
 db 3
 dw 59692
 db 1
 dw 63964
 db 3
 dw 55558
 db 1
 dw 60590
 db 3
 dw 56286
 db 1
 dw 59411
 db 3
 dw 55745
 db 1
 dw 56274
 db 3
 dw 57789
 db 3
 dw 50764
 db 3
 dw 54935
 db 3
 dw 49792
 db 3
 dw 57145
 db 1
 dw 55562
 db 3
 dw 55927
 db 1
 dw 57577
 db 3
 dw 57633
 db 1
 dw 60005
 db 3
 dw 58923
 db 3
 dw 50283
 db 3
 dw 59313
 db 1
 dw 63421
 db 3
 dw 59912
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
