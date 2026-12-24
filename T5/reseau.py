from micrograd.engine import Value
from math import isclose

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


#Etape 3

class Neurone : 
    def __init__(self, a : float, b : float, c : float) -> None :
        self.a = Value(a)
        self.b = Value(b)
        self.c = Value(c)
    
    def __call__(self, x = float | Value, y = float | Value) -> Value :
        return x * self.a + y * self.b + self.c

    def parametres(self):
        return [self.a, self.b, self.c]

def score_et(x, y) :
    return et(x, y).data

et = Neurone(a, b, c)
assert table(score_et) == [0, 0, 0, 1]
n = Neurone(2, -1, 1)
assert n(3, 4).data == fabrique(2, -1, 1)(3, 4)
assert n(3, 4).data == 3

from collections.abc import Callable

Score = Callable[[float, float], float]

#Etape 4

#grad est initialisé à 0 : c'est lui qui nous 
#indiquera de combien le score augmente 
#quand le poids passe de 2 à 3 

#dans backward(), le 1 de droite : self.grad = 1.0
#le mot Python qui fait parcourir les opérations en
#sens inverse : reversed

score = n(3, 4)
score.backward()

for i in n.parametres() :
    print(i.data, i.grad)

# Q2 – Effet du biais sur le score (étape 4.4)
# Si c augmente de 1, le score augmente de 1
# Pourquoi cette variation ne dépend-elle ni de x ni de y ?
# Parce que dans la formule du score, c est additionné donc
# son gradient vaut toujours 1 quelles que soient les entrées.

#Etape 5

#Dans relu() : si le score est négatif, Python choisit 0, 
# sinon self.data

# Q3 – Signaux pour (0, 1) avant apprentissage (étape 5.1)
# Gauche | score = 0.6 * 0 - 0.6 * 1 - 0.1 = -0.7| après ReLU = 0
# Droite | score = - 0.6 * 0 + 0.6 * 1 - 0.1 = 0.5 | après ReLU = 0.5

gauche = Neurone(0.6, -0.6, -0.1)
droite = Neurone(-0.6, 0.6, -0.1)
sortie = Neurone(0.5, 0.5, 0.1)

#Si on les recréait à chaque appel, on perdrait le poids et le
# modifié pendant l'apprentissage.

def reseau(x, y) :
    left = gauche(x, y).relu()
    right = droite(x, y).relu()
    return sortie(left, right)

assert isclose(reseau(0, 0).data, 0.10)
assert isclose(reseau(0, 1).data, 0.35)
assert isclose(reseau(1, 0).data, 0.35)
assert isclose(reseau(1, 1).data, 0.10)

#Etape 6

exemples = [(0,0,0),(0,1,1),(1,0,1),(1,1,0)]

def perte():
    total = Value(0)
    for i in exemples :
        écart = reseau(i[0],i[1])-i[2]
        écart_carré = écart**2
        total += écart_carré
    return total

assert isclose(perte().data, 0.865)

p = perte()
p.backward()

print(sortie.c.data, sortie.c.grad)

def entraine(tours, pas) :
    parametres = gauche.parametres() + droite.parametres() + sortie.parametres()
    assert len(parametres) == 9
    for i in range(tours):
        for k in parametres:
            k.grad = 0
        p = perte()
        p.backward()

        for l in parametres:
            l.data -= pas * l.grad

entraine(100, 0)
print("Perte pour 100 tours et pas 0 :", perte().data)

entraine(1, 0.05)
assert isclose(sortie.c.data, 0.21)

entraine(99, 0.05)
print("Perte pour 100 tours et pas 0.05 :", perte().data)
assert perte().data < 0.001

# Q4 – Pertes après 100 tours (étape 6.4)
# Pas de 0    | perte = 0.8650000000000001
# Pas de 0,05 | perte = 8.154278912260146e-06
# Effet du pas nul sur les paramètres et la perte :
# aucun effet car les paramètres ne sont pas modifiés 
# quand le pas est nul.

for i in exemples :
    prediction = reseau(i[0], i[1]).data
    print(i[0], i[1], prediction)

predictions = [int(reseau(i[0], i[1]).data > 0.5) for i in exemples]

print(predictions) #on retrouve bien [0, 1, 1, 0]