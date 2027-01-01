TALL EQU 28
STONE EQU 51062
B_STONE EQU 6
STORY EQU 1
rooms:
 db 1
 dw 59647
 db 1
 dw 63876
 db 1
 dw 56405
 db 1
 dw 62459
 db 1
 dw 58164
 db 1
 dw 63747
 db 1
 dw 61982
 db 1
 dw 64258
 db 1
 dw 57943
 db 1
 dw 64381
 db 1
 dw 61311
 db 1
 dw 63616
 db 1
 dw 51373
 db 1
 dw 61484
 db 1
 dw 55525
 db 1
 dw 62615
 db 1
 dw 55210
 db 1
 dw 64621
 db 1
 dw 56949
 db 1
 dw 63206
 db 1
 dw 59022
 db 1
 dw 58812
 db 1
 dw 56116
 db 1
 dw 62916
 db 1
 dw 56678
 db 1
 dw 61651
 db 1
 dw 54889
 db 1
 dw 58600
 db 1
 dw 57220
 db 1
 dw 62303
 db 1
 dw 59232
 db 1
 dw 62769
 db 1
 dw 60034
 db 1
 dw 64950
 db 1
 dw 50878
 db 1
 dw 64846
 db 1
 dw 49733
 db 1
 dw 61817
 db 1
 dw 57718
 db 1
 dw 64737
 db 1
 dw 60223
 db 1
 dw 64131
 db 1
 dw 54211
 db 1
 dw 63480
 db 1
 dw 51858
 db 1
 dw 60959
 db 1
 dw 58385
 db 1
 dw 65052
 db 1
 dw 55824
 db 1
 dw 59844
 db 1
 dw 54555
 db 1
 dw 60781
 db 1
 dw 53102
 db 1
 dw 61137
 db 1
 dw 53482
 db 1
 dw 63344
 db 1
 dw 53851
 db 1
 dw 59441
 db 1
 dw 52716
 db 1
 dw 62143
 db 1
 dw 50312
 db 1
 dw 60596
 db 1
 dw 52303
 db 1
 dw 63063
 db 1
 dw 49152
 db 1
 dw 64004
 db 1
 dw 57473
 db 1
 dw 64503
 db 1
 dw 60410
 db 1
 dw 65153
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
