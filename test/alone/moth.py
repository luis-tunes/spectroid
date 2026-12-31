# Falena's room the second time, and one with a lamp before it. See make moth.
from mk import *

rooms[0] = mk(4, 'chain', left=18, put=[(6, 15, 's'), (3, 16, 'k')])
rooms[1] = mk(4,
              'lens',
              right=18,
              put=[(30, 13, 'LL|LL|LL|LL|LL'), (3, 14, '====='), (24, 14, '====='),
                   (25, 7, 'F'), (5, 13, 'h'), (26, 13, 'h'), (15, 17, 'h')])
names[:2] = 'NO FLOOR', 'THE LENS'
near[:2] = (None, None, 1, None), (None, None, None, 0)
opens = {1: {'L': 'falena2'}}
when = {(1, 'F'): '!falena2', (1, 'h'): 'falena2'}
shot = None
blows = {}
