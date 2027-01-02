TALL EQU 20
STARTY EQU 52
STONE EQU 51384
B_STONE EQU 6
STORY EQU 1
rooms:
 db 1
 dw 64486
 db 1
 dw 63744
 db 1
 dw 63647
 db 1
 dw 61561
 db 1
 dw 64254
 db 1
 dw 59696
 db 1
 dw 64479
 db 1
 dw 63345
 db 1
 dw 56671
 db 1
 dw 60188
 db 1
 dw 63549
 db 1
 dw 62503
 db 1
 dw 61836
 db 1
 dw 60824
 db 1
 dw 64321
 db 1
 dw 59861
 db 1
 dw 64186
 db 1
 dw 63123
 db 1
 dw 61971
 db 1
 dw 60350
 db 1
 dw 61123
 db 1
 dw 58121
 db 1
 dw 54841
 db 1
 dw 61271
 db 1
 dw 59019
 db 1
 dw 59190
 db 1
 dw 54534
 db 1
 dw 56449
 db 1
 dw 60667
 db 1
 dw 60025
 db 1
 dw 64472
 db 1
 dw 61699
 db 1
 dw 64441
 db 1
 dw 62635
 db 1
 dw 62885
 db 1
 dw 63450
 db 1
 dw 59360
 db 1
 dw 60974
 db 1
 dw 64465
 db 1
 dw 62238
 db 1
 dw 63932
 db 1
 dw 62764
 db 1
 dw 63840
 db 1
 dw 59529
 db 1
 dw 58844
 db 1
 dw 58489
 db 1
 dw 57520
 db 1
 dw 63239
 db 1
 dw 55978
 db 1
 dw 58309
 db 1
 dw 56215
 db 1
 dw 57923
 db 1
 dw 55730
 db 1
 dw 57725
 db 1
 dw 56887
 db 1
 dw 60510
 db 1
 dw 55436
 db 1
 dw 57100
 db 1
 dw 57311
 db 1
 dw 58667
 db 1
 dw 64411
 db 1
 dw 61417
 db 1
 dw 62105
 db 1
 dw 62371
 db 1
 dw 64375
 db 1
 dw 64110
 db 1
 dw 55142
 db 1
 dw 63006
 db 1
 dw 64458
 db 1
 dw 64024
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
themes: db 0,0,128,64,0,0,132,4,4,4,132,4,4,133,5,5,5,5,197,5,134,6,6,6,6,6,6,7,135,7,7,200,8,8,4
zones:
 db 5,65,113,B_WATCH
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
 db 1,67,113,B_PENDULUM
 dw T_PENDULUM
 db 0,0
 db 4,69,107,B_SALT
 dw T_SALT
 db 0,0
 db 3,66,0,B_PRESS
 dw T_PRESS
 db 0,0
 db 2,68,108,B_PITCH
 dw T_PITCH
 db 0,0
 db 0,1,126,B_SLEEPER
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
