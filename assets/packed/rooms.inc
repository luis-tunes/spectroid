TALL EQU 20
STARTY EQU 52
STONE EQU 50934
B_STONE EQU 6
STORY EQU 1
rooms:
 db 1
 dw 60929
 db 1
 dw 60178
 db 1
 dw 60081
 db 1
 dw 57990
 db 1
 dw 60685
 db 1
 dw 56125
 db 1
 dw 60922
 db 1
 dw 59779
 db 1
 dw 53100
 db 1
 dw 56617
 db 1
 dw 59983
 db 1
 dw 58932
 db 1
 dw 58265
 db 1
 dw 57253
 db 1
 dw 60752
 db 1
 dw 56290
 db 1
 dw 60617
 db 1
 dw 59557
 db 1
 dw 58400
 db 1
 dw 56779
 db 1
 dw 57552
 db 1
 dw 54550
 db 1
 dw 51564
 db 1
 dw 57700
 db 1
 dw 55448
 db 1
 dw 55619
 db 1
 dw 51257
 db 1
 dw 52878
 db 1
 dw 57096
 db 1
 dw 56454
 db 1
 dw 60915
 db 1
 dw 58128
 db 1
 dw 60884
 db 1
 dw 59064
 db 1
 dw 59436
 db 1
 dw 59884
 db 1
 dw 55789
 db 1
 dw 57403
 db 1
 dw 60908
 db 1
 dw 58667
 db 1
 dw 60366
 db 1
 dw 59315
 db 1
 dw 60274
 db 1
 dw 55958
 db 1
 dw 55273
 db 1
 dw 54918
 db 1
 dw 53949
 db 1
 dw 59673
 db 1
 dw 52407
 db 1
 dw 54738
 db 1
 dw 52644
 db 1
 dw 54352
 db 1
 dw 52159
 db 1
 dw 54154
 db 1
 dw 53316
 db 1
 dw 56939
 db 1
 dw 51865
 db 1
 dw 53529
 db 1
 dw 53740
 db 1
 dw 55096
 db 1
 dw 60854
 db 1
 dw 57846
 db 1
 dw 58534
 db 1
 dw 58800
 db 1
 dw 50664
 db 1
 dw 59193
 db 1
 dw 60806
 db 1
 dw 60544
 db 1
 dw 60901
 db 1
 dw 60458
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
