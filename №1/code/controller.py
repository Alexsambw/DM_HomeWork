import numpy as np


def input_terms(x):
    clean = np.interp(x, [0.1, 0.4], [1, 0])
    smoke = np.interp(x, [0.1, 0.3, 0.5, 0.7, 0.9], [0.4, 0.8, 0.2, 0.9, 0.7])
    soot = np.interp(x, [0.6, 0.9], [0, 1])
    return clean, smoke, soot


def controller(x):
    a, b, c = input_terms(x)
    y = np.linspace(0, 100, 10001)

    quiet = np.interp(y, [20, 50], [1, 0])
    normal = np.interp(y, [20, 50, 80], [0, 1, 0])
    emergency = np.interp(y, [50, 80], [0, 1])

    mu = np.maximum.reduce([np.minimum(a, quiet), np.minimum(b, normal), np.minimum(c, emergency)])

    maximum = y[mu == mu.max()].mean()
    center = np.trapezoid(y * mu, y) / np.trapezoid(mu, y)
    return maximum, center


def alpha_cut(values, theta):
    return {x for x in values if values[x] >= theta}


if __name__ == '__main__':
    for x in [0.1, 0.9]:
        a, b, c = input_terms(x)
        maximum, center = controller(x)
        print(f'x = {x}: чисто = {a}, дым = {b}, гарь = {c}')
        print(f'Максимум: {maximum}%, центр тяжести: {center}%')


    for i, name in enumerate(['чисто', 'дым', 'гарь']):
        values = {j / 10: input_terms(j/10)[i] for j in range(11)}
        cuts = {h: alpha_cut(values, h) for h in values.values()}
        restored = {x: max(h for h in cuts if x in cuts[h]) for x in values}
        assert restored == values
        print(f'{name}: при x = 0.3 → {restored[0.3]}, при x=0.9 => {restored[0.9]}')
