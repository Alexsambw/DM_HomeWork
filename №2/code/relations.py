from itertools import product

X = [1, 2]
pairs = list(product(X, repeat=2))
total = reflexive = simmetric = sim_transitive = 0

for bits in product([0, 1], repeat=4):
    R = {pair for pair, bit in zip(pairs, bits) if bit}
    total += 1
    if all((x, x) in R for x in X):
        reflexive += 1
    if all((y, x) in R for x, y in R):
        simmetric += 1
        if all((x, z) in R for x, y in R for w, z in R if y == w):
            sim_transitive += 1

print('Всего:', total)
print('Рефлексивных:', reflexive)
print('Симметричных:', simmetric)
print('Симметричных + транзитивных:', sim_transitive)
