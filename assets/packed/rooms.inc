STONE EQU 55336
B_STONE EQU 6
rooms:
 db 1
 dw 50564
 db 3
 dw 54192
 db 1
 dw 49152
 db 3
 dw 55026
 db 3
 dw 52732
 db 3
 dw 58437
 db 1
 dw 51512
 db 3
 dw 55226
 db 1
 dw 57465
 db 3
 dw 58701
 db 3
 dw 53484
 db 3
 dw 58164
 db 1
 dw 62757
 db 3
 dw 56130
 db 1
 dw 58115
 db 3
 dw 56305
 db 1
 dw 61062
 db 3
 dw 57751
 db 1
 dw 62196
 db 3
 dw 58301
 db 3
 dw 53119
 db 3
 dw 54617
 db 1
 dw 52449
 db 3
 dw 57460
 db 1
 dw 64896
 db 3
 dw 55955
 db 3
 dw 52344
 db 3
 dw 54410
 db 3
 dw 51553
 db 3
 dw 56815
 db 1
 dw 56799
 db 3
 dw 57142
 db 1
 dw 61632
 db 3
 dw 58958
 db 3
 dw 50636
 db 3
 dw 59312
 db 1
 dw 53242
 db 3
 dw 56979
 db 1
 dw 63857
 db 3
 dw 59209
 db 3
 dw 51949
 db 3
 dw 58027
 db 1
 dw 54022
 db 1
 dw 65392
 db 1
 dw 56121
 db 3
 dw 55779
 db 3
 dw 53849
 db 3
 dw 59084
 db 1
 dw 64377
 db 3
 dw 55416
 db 1
 dw 60483
 db 3
 dw 56479
 db 1
 dw 58717
 db 3
 dw 55603
 db 1
 dw 55443
 db 3
 dw 57890
 db 3
 dw 51110
 db 3
 dw 54824
 db 3
 dw 49664
 db 3
 dw 56651
 db 1
 dw 54742
 db 3
 dw 57302
 db 1
 dw 59310
 db 3
 dw 57606
 db 1
 dw 59898
 db 3
 dw 58570
 db 3
 dw 50155
 db 3
 dw 58831
 db 1
 dw 63314
 db 3
 dw 59413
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
