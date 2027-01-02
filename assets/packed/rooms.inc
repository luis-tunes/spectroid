TALL EQU 20
STARTY EQU 52
STONE EQU 51640
B_STONE EQU 6
STORY EQU 1
rooms:
 db 1
 dw 64750
 db 1
 dw 64008
 db 1
 dw 63911
 db 1
 dw 61825
 db 1
 dw 64518
 db 1
 dw 59960
 db 1
 dw 64743
 db 1
 dw 63609
 db 1
 dw 56935
 db 1
 dw 60452
 db 1
 dw 63813
 db 1
 dw 62767
 db 1
 dw 62100
 db 1
 dw 61088
 db 1
 dw 64585
 db 1
 dw 60125
 db 1
 dw 64450
 db 1
 dw 63387
 db 1
 dw 62235
 db 1
 dw 60614
 db 1
 dw 61387
 db 1
 dw 58385
 db 1
 dw 55105
 db 1
 dw 61535
 db 1
 dw 59283
 db 1
 dw 59454
 db 1
 dw 54798
 db 1
 dw 56713
 db 1
 dw 60931
 db 1
 dw 60289
 db 1
 dw 64736
 db 1
 dw 61963
 db 1
 dw 64705
 db 1
 dw 62899
 db 1
 dw 63149
 db 1
 dw 63714
 db 1
 dw 59624
 db 1
 dw 61238
 db 1
 dw 64729
 db 1
 dw 62502
 db 1
 dw 64196
 db 1
 dw 63028
 db 1
 dw 64104
 db 1
 dw 59793
 db 1
 dw 59108
 db 1
 dw 58753
 db 1
 dw 57784
 db 1
 dw 63503
 db 1
 dw 56242
 db 1
 dw 58573
 db 1
 dw 56479
 db 1
 dw 58187
 db 1
 dw 55994
 db 1
 dw 57989
 db 1
 dw 57151
 db 1
 dw 60774
 db 1
 dw 55700
 db 1
 dw 57364
 db 1
 dw 57575
 db 1
 dw 58931
 db 1
 dw 64675
 db 1
 dw 61681
 db 1
 dw 62369
 db 1
 dw 62635
 db 1
 dw 64639
 db 1
 dw 64374
 db 1
 dw 55406
 db 1
 dw 63270
 db 1
 dw 64722
 db 1
 dw 64288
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
