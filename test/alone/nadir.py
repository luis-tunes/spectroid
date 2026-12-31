# The room of the First, and one with a lamp before it. See make nadir.
from mk import *

rooms[0] = mk(3, 'chain', right=18, put=[(6, 15, 's'), (12, 16, 'k')])
rooms[1] = mk(3,
              'face',
              left=18,
              right=18,
              put=[(30, 13, 'LL|LL|LL|LL|LL'), (2, 14, '======'), (24, 14, '======'),
                   (15, 8, 'I')])
rooms[2] = mk(3, 'chain', left=18)
names[:3] = 'THE BOTTOM', 'NADIR', 'THE HEART'
near[:3] = (None, None, None, 1), (None, None, 0, 2), (None, None, 1, None)
opens = {1: {'L': 'first'}}
when = {(1, 'I'): '!first'}
shot = None
blows = {}
