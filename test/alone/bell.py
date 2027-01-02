# The Choir's room, and one with a lamp before it. See make choir.
from mk import *

rooms[0] = mk(0, None, right=18, put=[(6, 15, 's'), (12, 16, 'k')])
rooms[1] = mk(0,
              'choir',
              left=18,
              right=18,
              put=[(0, 13, 'XX|XX|XX|XX|XX'), (30, 13, 'XX|XX|XX|XX|XX'), (15, 5, 'C'), (4, 13, '======'), (22, 13, '======')])
rooms[2] = mk(0, None, left=18)
names[:3] = 'THE STEP', 'THE BELL', 'THE WAY OUT'
near[:3] = (None, None, None, 1), (None, None, 0, 2), (None, None, 1, None)
opens = {1: {'X': 'choir'}}
when = {}
shot = None
blows = {}
