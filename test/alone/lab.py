# The first room as a gymnasium: hot air, steps, gaps, corners, foes, a cord that opens
# the way out, and the counterweight down to a cellar, in place of THE HEART. See make lab.
from mk import *

P = 'pppppp|pppppp'
e = names.index('THE HEART')
rooms[0] = mk(0,
              None,
              right=18,
              put=[(13, 18, HOLE), (13, 16, P), (8, 17, '##'), (10, 16, '##|##'),
                   (20, 16, '##|##'), (22, 15, '##|##|##'), (3, 2, '|'.join(['^^^^'] * 16)),
                   (4, 13, '===='), (9, 10, '=='), (14, 8, '=='), (19, 10, '###'),
                   (25, 9, '=='), (24, 12, '===='), (25, 16, '1'), (20, 6, 'n'),
                   (8, 4, '~' * 21 + '|~' * 12), (28, 5, '|'.join('~' * 8)), (28, 13, 'y'), (29, 13, 'X|X|X|X|X')])
rooms[e] = mk(0,
              None,
              top=(13, 19),
              put=[(13, 16, P), (3, 6, '|'.join(['^^^^'] * 12)), (8, 8, '====='),
                   (24, 8, '====='), (24, 13, '=====')])
names[0] = 'THE LAB'
names[e] = 'THE CELLAR'
at[e] = (0, 2)
gives[0, 'y'] = 'lab'
opens[0] = {'X': 'lab', '~': 'lab'}
near[0] = (None, e, None, 1)
near[e] = (0, None, None, None)
near[e - 1] = (None, None, e - 2, None)
shot = None
