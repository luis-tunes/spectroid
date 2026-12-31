# Falena's room, and one with a lamp before it. See make lens.
from mk import *

rooms[0] = mk(0, 'chain', right=18, put=[(6, 15, 's'), (12, 16, 'k')])
rooms[1] = mk(0,
              'lens',
              left=18,
              put=[(0, 13, 'XX|XX|XX|XX|XX'), (3, 14, '====='), (24, 14, '====='), (25, 7, 'F'),
                   (5, 13, 'h'), (26, 13, 'h'), (15, 17, 'h')])
names[:2] = 'THE STEP', 'THE LENS'
near[:2] = (None, None, None, 1), (None, None, 0, None)
opens = {1: {'X': 'falena'}}
when = {(1, 'F'): '!falena', (1, 'h'): 'falena2'}
shot = None
blows = {}
