# What fills each bank, and what is left. Reads what data.py and the assembler wrote.
import re, world
from game import sym

t = open('data.inc').read() + '\n' + open('rooms.inc').read()
eq = {n: int(v)
      for n, v in re.findall(r'(\S+) EQU (\d+)', t)}
part = lambda n: t.split('\n' + n + ':\n')[1]
at = [(int(b), int(a), 'sprites', n)
      for n, (b, a) in zip([k[2:] for k in eq if k[:2] == 'S_'],
                           re.findall(r'^ db (\d+),\d+\n dw (\d+)\n db \d+$',
                                      part('sprites').split('rooms:')[0], re.M))]
at += [(eq['B_' + k[2:]], v, 'tunes', k[2:]) for k, v in eq.items() if k[:2] == 'T_']
at += [(b, 49152, 'tunes', 'effects') for b in {eq['B_' + k[2:]]
                                                for k in eq if k[:2] == 'T_'}
       ] + [(eq['B_STONE'], eq['STONE'], 'stone', 'stone'), (eq['B_WING'], eq['WING'], 'sprites', 'wing'),
            (3, eq['THIRD'], 'sprites', 'third'), (3, eq['EYES'], 'sprites', 'eyes')]
r = re.findall(r'^ db (\d+)\n dw (\d+)', part('rooms').split('names:')[0], re.M)
assert len(r) == 2 * len(world.rooms)
at += [(int(b), int(a), 'rooms', world.names[i // 2]) for i, (b, a) in enumerate(r)]
end = {int(b): 49152 + int(n) for b, n in sorted(re.findall(r'^; bank (\d) (\d+)', t, re.M))}
size = {}
kind = {}
at.sort()
for i, (b, a, k, n) in enumerate(at):
    d = (at[i + 1][1] if i + 1 < len(at) and at[i + 1][0] == b else end[b]) - a
    size[k, n] = size.get((k, n), 0) + d
    kind[b, k] = kind.get((b, k), 0) + d
top = lambda b: {
    sym['B_FAR']: sym['FAR'], sym['B_FOES']: sym['SWIFT'], sym['B_HYMN']: sym['HYMN'],
    sym['B_EVENTS']: sym['EVENTS']
}.get(b, 65536)
print('bank   sprites  tunes  rooms  stone   free')
for b in end:
    print(f'{b:4}', *(f'{kind.get((b,k),0):8}' for k in ('sprites', 'tunes', 'rooms', 'stone')),
          f'{top(b)-end[b]:6}')
print('free in banks', sum(top(b) - e for b, e in end.items()))
print('free code', sym['BUF'] - sym['codeend'], '  free far code', 65536 - sym['farend'],
      '  free swift code', 65536 - sym['swiftend'], '  free hymn code', 65536 - sym['hymnend'],
      '  free events code', 65536 - sym['eventsend'], '  free tables and variables',
      0xBDBD - sym['varsend'])
for k in ('rooms', 'sprites'):  # tunes share their bars, so only their total means anything
    q = sorted(((d, n) for (j, n), d in size.items() if j == k), reverse=True)
    print(f'\n{k}, largest first')
    print('\n'.join(f'  {n:16}{d:6}' for d, n in q[:16]))
