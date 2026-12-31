STONE EQU 52790
B_STONE EQU 6
rooms:
 db 1
 dw 50625
 db 3
 dw 55235
 db 1
 dw 49152
 db 3
 dw 56061
 db 3
 dw 54261
 db 3
 dw 59288
 db 3
 dw 52234
 db 3
 dw 59682
 db 1
 dw 57832
 db 3
 dw 59552
 db 3
 dw 54648
 db 3
 dw 59151
 db 1
 dw 63838
 db 3
 dw 56785
 db 1
 dw 60362
 db 3
 dw 57134
 db 1
 dw 62143
 db 3
 dw 58732
 db 1
 dw 63277
 db 3
 dw 58874
 db 3
 dw 53081
 db 3
 dw 55013
 db 1
 dw 54185
 db 3
 dw 58443
 db 3
 dw 50293
 db 3
 dw 56607
 db 3
 dw 53873
 db 3
 dw 55667
 db 3
 dw 52665
 db 3
 dw 57476
 db 1
 dw 54978
 db 3
 dw 57970
 db 1
 dw 62713
 db 3
 dw 60064
 db 3
 dw 51760
 db 3
 dw 60309
 db 1
 dw 51573
 db 3
 dw 57807
 db 1
 dw 59753
 db 3
 dw 59938
 db 3
 dw 53478
 db 3
 dw 59014
 db 1
 dw 55747
 db 3
 dw 58589
 db 1
 dw 52470
 db 3
 dw 57308
 db 3
 dw 49792
 db 3
 dw 60190
 db 1
 dw 64938
 db 3
 dw 55874
 db 1
 dw 53341
 db 3
 dw 57643
 db 1
 dw 60964
 db 3
 dw 56244
 db 1
 dw 57179
 db 3
 dw 58287
 db 3
 dw 50789
 db 3
 dw 55453
 db 1
 dw 58482
 db 3
 dw 56960
 db 1
 dw 56467
 db 3
 dw 56426
 db 1
 dw 59130
 db 3
 dw 58131
 db 1
 dw 61558
 db 3
 dw 59421
 db 3
 dw 51279
 db 3
 dw 59811
 db 1
 dw 64395
 db 3
 dw 60410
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
