TALL EQU 20
STARTY EQU 52
STONE EQU 51190
B_STONE EQU 6
STORY EQU 1
rooms:
 db 1
 dw 64460
 db 1
 dw 63597
 db 1
 dw 63500
 db 1
 dw 61531
 db 1
 dw 64180
 db 1
 dw 59666
 db 1
 dw 64453
 db 1
 dw 63198
 db 1
 dw 56641
 db 1
 dw 60158
 db 1
 dw 63402
 db 1
 dw 62473
 db 1
 dw 61806
 db 1
 dw 60794
 db 1
 dw 64247
 db 1
 dw 59831
 db 1
 dw 64112
 db 1
 dw 62976
 db 1
 dw 61941
 db 1
 dw 60320
 db 1
 dw 61093
 db 1
 dw 58091
 db 1
 dw 55105
 db 1
 dw 61241
 db 1
 dw 58989
 db 1
 dw 59160
 db 1
 dw 54798
 db 1
 dw 56419
 db 1
 dw 60637
 db 1
 dw 59995
 db 1
 dw 64446
 db 1
 dw 61669
 db 1
 dw 64415
 db 1
 dw 62605
 db 1
 dw 62855
 db 1
 dw 63303
 db 1
 dw 59330
 db 1
 dw 60944
 db 1
 dw 64439
 db 1
 dw 62208
 db 1
 dw 63785
 db 1
 dw 62734
 db 1
 dw 63693
 db 1
 dw 59499
 db 1
 dw 58814
 db 1
 dw 58459
 db 1
 dw 57490
 db 1
 dw 63092
 db 1
 dw 55948
 db 1
 dw 58279
 db 1
 dw 56185
 db 1
 dw 57893
 db 1
 dw 55700
 db 1
 dw 57695
 db 1
 dw 56857
 db 1
 dw 60480
 db 1
 dw 55406
 db 1
 dw 57070
 db 1
 dw 57281
 db 1
 dw 58637
 db 1
 dw 64385
 db 1
 dw 61387
 db 1
 dw 62075
 db 1
 dw 62341
 db 1
 dw 64349
 db 1
 dw 63963
 db 1
 dw 64301
 db 1
 dw 64039
 db 1
 dw 64432
 db 1
 dw 63877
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
