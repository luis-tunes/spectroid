TALL EQU 20
STONE EQU 50934
B_STONE EQU 6
STORY EQU 1
rooms:
 db 1
 dw 58921
 db 1
 dw 57932
 db 1
 dw 57011
 db 1
 dw 56335
 db 1
 dw 58614
 db 1
 dw 56790
 db 1
 dw 58815
 db 1
 dw 57645
 db 1
 dw 51918
 db 1
 dw 55975
 db 1
 dw 57335
 db 1
 dw 56901
 db 1
 dw 55726
 db 1
 dw 56216
 db 1
 dw 58474
 db 1
 dw 55599
 db 1
 dw 58546
 db 1
 dw 58401
 db 1
 dw 53355
 db 1
 dw 54942
 db 1
 dw 54228
 db 1
 dw 53888
 db 1
 dw 50575
 db 1
 dw 54525
 db 1
 dw 53171
 db 1
 dw 55472
 db 1
 dw 50254
 db 1
 dw 52352
 db 1
 dw 53714
 db 1
 dw 54377
 db 1
 dw 58776
 db 1
 dw 56097
 db 1
 dw 58904
 db 1
 dw 58095
 db 1
 dw 49745
 db 1
 dw 57120
 db 1
 dw 54059
 db 1
 dw 56677
 db 1
 dw 58883
 db 1
 dw 58175
 db 1
 dw 56564
 db 1
 dw 57228
 db 1
 dw 56450
 db 1
 dw 57840
 db 1
 dw 52564
 db 1
 dw 54807
 db 1
 dw 58015
 db 1
 dw 58252
 db 1
 dw 51175
 db 1
 dw 53536
 db 1
 dw 51675
 db 1
 dw 54671
 db 1
 dw 51427
 db 1
 dw 55342
 db 1
 dw 52139
 db 1
 dw 57440
 db 1
 dw 50876
 db 1
 dw 52983
 db 1
 dw 52774
 db 1
 dw 55209
 db 1
 dw 58853
 db 1
 dw 57746
 db 1
 dw 55076
 db 1
 dw 57543
 db 1
 dw 49152
 db 1
 dw 55853
 db 1
 dw 58681
 db 1
 dw 58328
 db 1
 dw 58938
 db 1
 dw 58729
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
