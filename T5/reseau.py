#Etape 1

def fabrique(a : float, b : float, c : float) -> Score :
    def score(x : float, y : float) -> float :
        return a * x + b * y + c
    return score

score = fabrique(2, -1, -1)
assert score(1, 0) == 1
assert score(1, 1) == 0
assert score(0, 1) == -2