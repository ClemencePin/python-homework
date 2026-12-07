"""T3 – votre bot : il reçoit l'état de la partie, et répond une direction.

Binôme : Clémence Pin
         Stanislas Dupont
         Arris Bouzouane

L'arène appelle move(state, me) à chaque tour ; ⁠ me ⁠ est l'indice de votre
serpent dans state.snakes. Pas de pygame ici : l'arène joue sans fenêtre.
"""

from collections import deque  # noqa: F401  (pour l'étape 5)

from game import DIRECTIONS, Direction, State, Tile, in_scope, is_reverse, step  # noqa: F401


def safe_moves(state: State, me: int) -> list[Direction]:

    directions_possibles = []

    for direction in DIRECTIONS :
        if not is_reverse(direction, state.snakes[me].direction):

            moves = [snake.direction for snake in state.snakes]
            moves[me] = direction

            if step(state, tuple(moves)).snakes[me].alive :
                directions_possibles.append(direction)

    return directions_possibles


def sure_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, quoi que fasse l'autre.

    En solo, ce sont les mêmes que safe_moves.
    """
    if len(state.snakes) == 1 :
        return safe_moves(state, me)
    else:
        directions_possibles=[]
        for d in safe_moves(state,me) :
            x=0
            for direction in DIRECTIONS :
                moves = [snake.direction for snake in state.snakes]
                moves[1-me] = direction
                moves[me]=d
                if step(state, tuple(moves)).snakes[me].alive :
                    x+=1
            if x==4 :
                directions_possibles.append(d)
    return directions_possibles
    


def neighbours(state: State, tile: Tile) -> list[tuple[Direction, Tile]]:
    """Les cases libres voisines de ⁠ tile ⁠, avec la direction pour y aller."""
    obstacles = {t for snake in state.snakes for t in snake.body}
    result = []
    for d in DIRECTIONS:
        nxt = (tile[0] + d[0], tile[1] + d[1])
        if in_scope(nxt) and nxt not in obstacles:
            result.append((d, nxt))
    return result


def distances(state: State, start: Tile) -> dict[Tile, int]:
    """La distance de ⁠ start ⁠ à chaque case libre atteignable (parcours en largeur)."""
    dist = {start : 0}
    queue = deque([start])

    while len(queue)>0 :
        tile = queue.popleft()
        
        for direction, voisine in neighbours(state,tile) :
            if voisine not in dist :
                dist[voisine] = dist[tile] + 1   
                queue.append(voisine)
    
    return dist


def first_step(state: State, start: Tile, goal: Tile) -> Direction | None:
    """La première direction d'un plus court chemin de ⁠ start ⁠ à ⁠ goal ⁠, ou None."""
    first_dir = {voisine : direction for direction , voisine in neighbours(state,start)}
    queue = deque([start])
    deja_vue = {start}
    if start == goal:
        return None
    while queue :
        tile = queue.popleft()
        for direction, voisine in neighbours(state,tile) :
            if voisine in deja_vue :
                continue
            deja_vue.add(voisine)
            if tile == start: #permet de gérer la première itération 
                first_dir[voisine]=direction
            else :
                first_dir[voisine]= first_dir[tile]
            if voisine == goal :
                return first_dir[voisine]
            queue.append(voisine)
        
    return None


def move(state: State, me: int) -> Direction:
    # Pour l'instant : tout droit. Étape 4 : une direction de safe_moves.
    # Étape 6 : vers le fruit, par le plus court chemin.
    # Étape 7 : les directions de sure_moves d'abord, celles de safe_moves à défaut.
    directions_possibles = sure_moves(state, me)
    
    
    direction = first_step(state, state.snakes[me].head(), state.fruit)
    if direction in directions_possibles:
        return direction
    if directions_possibles != [] :
        return directions_possibles[0]
    return state.snakes[me].direction