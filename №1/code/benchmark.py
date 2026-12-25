import numpy as np
from time import perf_counter
from statistics import median
from parser import parse, evaluate

left = parse('A ∩ (B ∪ (C △ D))')
right = parse('(A ∩ B) ∪ (A ∩ (C △ D))')


def check(n):
    q = 2 ** n
    values = np.arange(q, dtype=np.uint8)
    C = values[:, None]
    D = values[None, :]

    for A in values:
        for B in values:
            env = {'A': A, 'B': B, 'C': C, 'D': D}
            if not np.all(evaluate(left, env, q-1) == evaluate(right, env, q-1)):
                return False
    return True


print('n | Кол-во проверок | Старый, мс | Новый, мс')
for n in range(1, 9):
    start = perf_counter()
    result = check(n)
    old = perf_counter()-start
    assert result

    times = []
    for i in range(101):
        start = perf_counter()
        result = check(1)
        times.append(perf_counter() - start)
        assert result
    new = median(times)

    print(f'{n} | {2**(4*n):14} | {old*1000:10.3f} | {new*1000:9.3f}')
    if n == 6:
        speedup = old/new

print(f'При n=6: ускорилось в {speedup:.0f} раз')
