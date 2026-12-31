STONE EQU 53492
B_STONE EQU 6
rooms:
 db 1
 dw 50564
 db 1
 dw 65217
 db 1
 dw 49152
 db 3
 dw 54763
 db 3
 dw 52687
 db 3
 dw 58316
 db 1
 dw 51512
 db 3
 dw 54963
 db 1
 dw 56799
 db 3
 dw 58580
 db 3
 dw 53439
 db 3
 dw 58043
 db 1
 dw 62091
 db 3
 dw 55867
 db 1
 dw 57449
 db 3
 dw 56042
 db 1
 dw 60396
 db 3
 dw 57630
 db 1
 dw 61530
 db 3
 dw 58180
 db 3
 dw 53074
 db 3
 dw 54354
 db 1
 dw 52449
 db 3
 dw 57196
 db 1
 dw 64230
 db 3
 dw 55692
 db 3
 dw 52299
 db 3
 dw 54147
 db 3
 dw 51508
 db 3
 dw 56552
 db 3
 dw 50619
 db 3
 dw 56879
 db 1
 dw 60966
 db 3
 dw 58837
 db 3
 dw 50145
 db 1
 dw 65435
 db 1
 dw 53242
 db 3
 dw 56716
 db 1
 dw 63191
 db 3
 dw 59088
 db 3
 dw 51904
 db 3
 dw 57906
 db 1
 dw 54022
 db 3
 dw 57487
 db 1
 dw 56121
 db 3
 dw 55516
 db 3
 dw 53804
 db 3
 dw 58963
 db 1
 dw 63711
 db 3
 dw 55153
 db 1
 dw 59817
 db 3
 dw 56216
 db 1
 dw 58051
 db 3
 dw 55340
 db 1
 dw 55443
 db 3
 dw 57769
 db 3
 dw 51065
 db 3
 dw 54561
 db 1
 dw 64726
 db 3
 dw 56388
 db 1
 dw 54742
 db 3
 dw 57038
 db 1
 dw 58644
 db 3
 dw 57342
 db 1
 dw 59232
 db 3
 dw 58449
 db 3
 dw 49664
 db 3
 dw 58710
 db 1
 dw 62648
 db 3
 dw 59191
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
HAVEN EQU 13
