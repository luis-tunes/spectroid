STONE EQU 53768
B_STONE EQU 6
rooms:
 db 1
 dw 50564
 db 3
 dw 54268
 db 1
 dw 49152
 db 3
 dw 55109
 db 3
 dw 52770
 db 3
 dw 58519
 db 3
 dw 51556
 db 3
 dw 58913
 db 1
 dw 56927
 db 3
 dw 58783
 db 3
 dw 53903
 db 3
 dw 58382
 db 1
 dw 62829
 db 3
 dw 56212
 db 1
 dw 58186
 db 3
 dw 56387
 db 1
 dw 61134
 db 3
 dw 57963
 db 1
 dw 62268
 db 3
 dw 58105
 db 3
 dw 53538
 db 3
 dw 54486
 db 1
 dw 53280
 db 3
 dw 57529
 db 1
 dw 64949
 db 3
 dw 55859
 db 3
 dw 52382
 db 3
 dw 54697
 db 3
 dw 53157
 db 3
 dw 57373
 db 1
 dw 54073
 db 3
 dw 57056
 db 1
 dw 61704
 db 3
 dw 59295
 db 3
 dw 50636
 db 3
 dw 59540
 db 1
 dw 51512
 db 3
 dw 56893
 db 1
 dw 57577
 db 3
 dw 59169
 db 3
 dw 51987
 db 3
 dw 58245
 db 1
 dw 54842
 db 3
 dw 57820
 db 1
 dw 52409
 db 3
 dw 56561
 db 1
 dw 64448
 db 3
 dw 59421
 db 1
 dw 63929
 db 3
 dw 55309
 db 1
 dw 60555
 db 3
 dw 56037
 db 1
 dw 58788
 db 3
 dw 55496
 db 1
 dw 56274
 db 3
 dw 57217
 db 3
 dw 51110
 db 3
 dw 54904
 db 3
 dw 49664
 db 3
 dw 56729
 db 1
 dw 55562
 db 3
 dw 55678
 db 1
 dw 59382
 db 3
 dw 57675
 db 1
 dw 59970
 db 3
 dw 58652
 db 3
 dw 50155
 db 3
 dw 59042
 db 1
 dw 63386
 db 3
 dw 59641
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
