STONE EQU 52790
B_STONE EQU 6
rooms:
 db 1
 dw 59507
 db 1
 dw 63423
 db 1
 dw 56265
 db 1
 dw 62137
 db 1
 dw 58024
 db 1
 dw 63294
 db 1
 dw 61502
 db 1
 dw 63928
 db 1
 dw 57803
 db 1
 dw 64051
 db 1
 dw 64823
 db 1
 dw 63805
 db 1
 dw 51818
 db 1
 dw 61823
 db 1
 dw 55385
 db 1
 dw 62293
 db 1
 dw 55070
 db 1
 dw 64291
 db 1
 dw 56809
 db 1
 dw 62884
 db 1
 dw 58882
 db 1
 dw 58672
 db 1
 dw 55976
 db 1
 dw 62594
 db 1
 dw 56538
 db 1
 dw 61171
 db 1
 dw 54749
 db 1
 dw 58460
 db 1
 dw 57080
 db 1
 dw 61981
 db 1
 dw 59092
 db 1
 dw 62447
 db 1
 dw 59894
 db 1
 dw 64620
 db 1
 dw 50878
 db 1
 dw 64516
 db 1
 dw 49733
 db 1
 dw 61337
 db 1
 dw 57578
 db 1
 dw 64407
 db 1
 dw 60083
 db 1
 dw 63678
 db 1
 dw 54071
 db 1
 dw 63158
 db 1
 dw 51373
 db 1
 dw 60819
 db 1
 dw 58245
 db 1
 dw 64722
 db 1
 dw 55684
 db 1
 dw 59704
 db 1
 dw 54415
 db 1
 dw 60641
 db 1
 dw 52615
 db 1
 dw 60997
 db 1
 dw 52995
 db 1
 dw 63022
 db 1
 dw 53364
 db 1
 dw 59301
 db 1
 dw 52229
 db 1
 dw 61663
 db 1
 dw 50312
 db 1
 dw 60456
 db 1
 dw 53724
 db 1
 dw 62741
 db 1
 dw 49152
 db 1
 dw 63551
 db 1
 dw 57333
 db 1
 dw 64173
 db 1
 dw 60270
 db 1
 dw 64923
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
