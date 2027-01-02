TALL EQU 20
STARTY EQU 52
STONE EQU 50934
B_STONE EQU 6
STORY EQU 1
rooms:
 db 1
 dw 60270
 db 1
 dw 59197
 db 1
 dw 59100
 db 1
 dw 56462
 db 1
 dw 59933
 db 1
 dw 55219
 db 1
 dw 60263
 db 1
 dw 58593
 db 1
 dw 52921
 db 1
 dw 55548
 db 1
 dw 59002
 db 1
 dw 57406
 db 1
 dw 56871
 db 1
 dw 55870
 db 1
 dw 60000
 db 1
 dw 55384
 db 1
 dw 59865
 db 1
 dw 58030
 db 1
 dw 57006
 db 1
 dw 55710
 db 1
 dw 56168
 db 1
 dw 54169
 db 1
 dw 51578
 db 1
 dw 56316
 db 1
 dw 54709
 db 1
 dw 54880
 db 1
 dw 51257
 db 1
 dw 53350
 db 1
 dw 54535
 db 1
 dw 56020
 db 1
 dw 60149
 db 1
 dw 57911
 db 1
 dw 60239
 db 1
 dw 59559
 db 1
 dw 57790
 db 1
 dw 58903
 db 1
 dw 55050
 db 1
 dw 58373
 db 1
 dw 60218
 db 1
 dw 59639
 db 1
 dw 58260
 db 1
 dw 58486
 db 1
 dw 58146
 db 1
 dw 59387
 db 1
 dw 53562
 db 1
 dw 56736
 db 1
 dw 59479
 db 1
 dw 59716
 db 1
 dw 52178
 db 1
 dw 54357
 db 1
 dw 52678
 db 1
 dw 56600
 db 1
 dw 52430
 db 1
 dw 57538
 db 1
 dw 53137
 db 1
 dw 58698
 db 1
 dw 51879
 db 1
 dw 53981
 db 1
 dw 53772
 db 1
 dw 57273
 db 1
 dw 60188
 db 1
 dw 59293
 db 1
 dw 57140
 db 1
 dw 58801
 db 1
 dw 50664
 db 1
 dw 57668
 db 1
 dw 60054
 db 1
 dw 59792
 db 1
 dw 60256
 db 1
 dw 60102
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
