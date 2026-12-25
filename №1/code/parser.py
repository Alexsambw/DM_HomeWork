import re
from itertools import product


def powerset(a):
    result = []
    s = a
    while s:
        result.append(s)
        s = (s - 1) & a
    return [0] + result[::-1]


def subset(a, b):
    return (a & b) == a


def cardinality(a):
    return a.bit_count()


priority = {'∪': 1, '△': 2, '∖': 3, '∩': 4}
variable = r'[A-Za-z][A-Za-z0-9_]*'


def parse(text):
    text = text.replace('\\', '∖').replace('~', '¬')
    tokens = re.findall(variable + r'|[^\s]', text)[::-1]

    def expression(p):
        if not tokens:
            raise ValueError('Логическое выражение не закончено')
        token = tokens.pop()

        if token == '¬':
            left = ('¬', expression(5))
        elif token == '(':
            left = expression(1)
            if not tokens or tokens.pop() != ')':
                raise ValueError('Нет закрывающей скобки')
        elif re.fullmatch(variable, token):
            left = token
        else:
            raise ValueError(f'Некорректный токен: {token}')

        while tokens and priority.get(tokens[-1], 0) >= p:
            op = tokens.pop()
            left = (op, left, expression(priority[op] + 1))
        return left

    tree = expression(1)
    if tokens:
        raise ValueError(f'Лишний токен: {tokens[-1]}')
    return tree


def evaluate(tree, env, full):
    if isinstance(tree, str):
        return env[tree]

    op = tree[0]
    a = evaluate(tree[1], env, full)
    if op == '¬':
        return full ^ a

    b = evaluate(tree[2], env, full)
    if op == '∪':
        return a | b
    if op == '∩':
        return a & b
    if op == '∖':
        return a & (full ^ b)
    if op == '△':
        return a ^ b


def check(left, right, n, fast=False):
    if n < 0:
        raise ValueError('n должно быть неотрицательным')
    names = sorted(set(re.findall(variable, left + ' ' + right)))
    left, right = parse(left), parse(right)

    if fast:
        n = min(n, 1)

    full = 2 ** n - 1
    count = 0
    for masks in product(range(full + 1), repeat=len(names)):
        env = dict(zip(names, masks))
        count += 1
        if evaluate(left, env, full) != evaluate(right, env, full):
            example = {name: {i for i in range(n) if mask & (1 << i)}
                       for name, mask in env.items()}
            return 'есть контрпример', count, example

    return 'верно всегда', count, None


if __name__ == '__main__':
    tests = [
        ('¬(A ∪ B)', '¬A ∩ ¬B', True),
        ('¬(A ∩ B)', '¬A ∪ ¬B', True),
        ('A ∩ (B ∪ C)', '(A ∩ B) ∪ (A ∩ C)', True),
        ('¬¬A', 'A', True),
        ('A ∖ B', 'A', False),
        ('A △ B', 'B △ A', True),
        ('(A ∖ B) ∖ C', 'A ∖ (B ∖ C)', False)
    ]

    for left, right, expected in tests:
        print(f'{left} = {right}')
        print('Предположение:', 'верно всегда' if expected else 'есть контрпример')
        for fast in [False, True]:
            verdict, count, example = check(left, right, 2, fast)
            result = f'{verdict}, проверено: {count}'
            if example is not None:
                result += f', {example}'
            print('Быстрый:' if fast else 'Полный:', result)
