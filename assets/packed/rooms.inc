TALL EQU 20
STONE EQU 50934
B_STONE EQU 6
STORY EQU 1
rooms:
 db 1
 dw 58800
 db 1
 dw 57832
 db 1
 dw 56811
 db 1
 dw 56248
 db 1
 dw 58609
 db 1
 dw 57236
 db 1
 dw 58694
 db 1
 dw 57545
 db 1
 dw 51844
 db 1
 dw 55888
 db 1
 dw 57027
 db 1
 dw 56701
 db 1
 dw 55761
 db 1
 dw 56129
 db 1
 dw 58374
 db 1
 dw 55634
 db 1
 dw 58446
 db 1
 dw 58301
 db 1
 dw 53822
 db 1
 dw 55251
 db 1
 dw 54140
 db 1
 dw 52909
 db 1
 dw 50848
 db 1
 dw 54438
 db 1
 dw 53292
 db 1
 dw 55507
 db 1
 dw 50228
 db 1
 dw 52278
 db 1
 dw 53476
 db 1
 dw 54290
 db 1
 dw 58655
 db 1
 dw 56010
 db 1
 dw 58783
 db 1
 dw 57995
 db 1
 dw 49733
 db 1
 dw 57132
 db 1
 dw 53989
 db 1
 dw 56590
 db 1
 dw 58762
 db 1
 dw 58075
 db 1
 dw 56477
 db 1
 dw 56920
 db 1
 dw 56363
 db 1
 dw 57740
 db 1
 dw 52490
 db 1
 dw 54720
 db 1
 dw 57915
 db 1
 dw 58152
 db 1
 dw 51385
 db 1
 dw 53650
 db 1
 dw 51616
 db 1
 dw 54585
 db 1
 dw 51137
 db 1
 dw 55121
 db 1
 dw 52065
 db 1
 dw 57340
 db 1
 dw 50549
 db 1
 dw 53104
 db 1
 dw 52700
 db 1
 dw 54988
 db 1
 dw 58732
 db 1
 dw 57646
 db 1
 dw 54855
 db 1
 dw 57443
 db 1
 dw 49152
 db 1
 dw 55380
 db 1
 dw 58514
 db 1
 dw 58228
 db 1
 dw 58817
 db 1
 dw 58562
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
