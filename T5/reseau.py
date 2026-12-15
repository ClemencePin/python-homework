#Etape 1

def fabrique(a : float, b : float, c : float) -> Score :
    def score(x : float, y : float) -> float :
        return a * x + b * y + c
    return score

score = fabrique(2, -1, -1)
assert score(1, 0) == 1
assert score(1, 1) == 0
assert score(0, 1) == -2


#Etape 2

def table(score : Score) -> list[int] :
    return [score(0,0) > 0, score(0,1) > 0, score(1,0) > 0, score(1,1) > 0]

a = 1
b = 1
c = -1

assert table(fabrique(a, b, c)) == [0, 0, 0, 1]

# Q1 – XOR avec un seul score affine et un seuil (étape 2)
# Possible ou impossible ? Impossible
# Justification valable pour tous les coefficients réels :
# Soient a, b, c des réels
# Lampe éteinte pour (0,0) impose : c <= 0       (1)
# Lampe allumée pour (1,0) impose : a + c > 0    (2)
# Lampe allumée pour (0,1) impose : b + c > 0    (3)
# Pour avoir lampe éteinte pour (1,1) on devrait avoir : a + b + c <= 0  (4)
# On a : (2) + (3) = a + b + 2c > 0    d'où a + b + c > -c
# Or c <= 0 d'après (1)
# Donc a + b + c > 0  d'où l'impossibilité de vérifier (4)