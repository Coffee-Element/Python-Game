from pynput import keyboard
from pynput.keyboard import Key
import os
import subprocess
import math
import random
import time

map = ['"'] * 1500
mapxy = [50, 30]
creaturemap = [] + map
playerxy = [25, 15]
playprevpos = [] + playerxy
Health = [10, 10, 1, 2] # min, max, regen, 1/chance+1 of regen
Stamina = [3, 3] # min, max
Mana = [10, 10, 2] # min, max, regen
Power = [1, 1, 1] # Physical, Ranged, Magical
Log = ["you awaken, disoriented."]

enemy = ['k']

Enemy = []
EnemyLoc = []
EnemyHealth = []
EnemyDamage = []
EnemySpeed = []

def enemy_move(): # iterate through each enemy, performing their actions
    global Enemy
    global EnemyLoc
    global EnemyHealth
    global EnemyDamage
    global EnemySpeed

    global enemy

    global creaturemap
    global map
    global mapxy

    global playerxy
    global Health
    global Log

    for Loc in EnemyLoc:
        hitplayer = False
        xy = ecalp(Loc, mapxy[0])
        for i in range(EnemySpeed[EnemyLoc.index(Loc)]):
            creaturemap[Loc] = map[Loc]
            
            if random.randint(0, 1) == 0:
                if xy[0] > playerxy[0]:
                    xy[0] -= 1
                if xy[0] < playerxy[0]:
                    xy[0] += 1
            else:
                if xy[1] > playerxy[1]:
                    xy[1] -= 1
                if xy[1] < playerxy[1]:
                    xy[1] += 1

            Loc2 = place(xy[0], xy[1], mapxy[0], mapxy[1])

            if creaturemap[Loc2] == '#' or creaturemap[Loc2] == '=' or creaturemap[Loc2] == '@' or any(creaturemap[Loc2] == enemee for enemee in enemy):
                if creaturemap[Loc2] == '@':
                    hitplayer = True
                Loc2 = Loc
                xy = ecalp(Loc, mapxy[0])
        creaturemap[Loc2] = Enemy[EnemyLoc.index(Loc)]
        EnemyLoc[EnemyLoc.index(Loc)] = Loc2
            
        if hitplayer == True:
            Health[0] -= random.randint(1, EnemyDamage[EnemyLoc.index(Loc)])

def spawn_enemy(Char, Loc, HP, Dmg, Spd): # spawns an enemy based on an absolute coordinate
    global Enemy
    global EnemyLoc
    global EnemyHealth
    global EnemyDamage
    global EnemySpeed

    Enemy.append(Char)
    EnemyLoc.append(Loc)
    EnemyHealth.append(HP)
    EnemyDamage.append(Dmg)
    EnemySpeed.append(Spd)

    global creaturemap
    global mapxy
    global playerxy

    creaturemap[Loc] = Char

def kill_enemy(ID): # removes an enemy from the lists
    global creaturemap
    global map

    global Enemy
    global EnemyLoc
    global EnemyHealth
    global EnemyDamage
    global EnemySpeed

    loc = EnemyLoc[ID]

    del Enemy[ID]
    del EnemyLoc[ID]
    del EnemyHealth[ID]
    del EnemyDamage[ID]
    del EnemySpeed[ID]

    creaturemap[loc] = map[loc]

def gen_room(roomx, roomy, offx, offy, room): # generates a room based on specific tiles given
    global map
    global mapxy

    offset = ((offy - 1) * mapxy[0]) + offx - 1

    tile = 0
    for y in range(roomy):
        for z in range(roomx):
            map[offset + tile] = room[tile]
            tile += 1
        offset += mapxy[0] - roomx

def gen_box(roomx, roomy, offx, offy): #generates a box similar to gen_room
    global map
    global mapxy

    room = (['#'] * roomx) + ((['#'] + (['"'] * (roomx-2)) + ['#']) * (roomy - 2)) + (['#'] * roomx)

    offset = ((offy - 1) * mapxy[0]) + offx - 1

    tile = 0
    for y in range(roomy):
        for z in range(roomx):
            map[offset + tile] = room[tile]
            tile += 1
        offset += mapxy[0] - roomx

def gen_doors(gapx, gapy): # draws streaks across the map horizontally and vertically, with specified gaps between lines. Places doors in valid places on the line.
    global mapxy
    global map

    for tiley in range(0, mapxy[1], gapy): # door generation, draws horizontal lines +- one tile every 'gapy' tiles, checks if there's a wall above and below
        for tilex in range(mapxy[0]):
            rand = random.randint(-1, 1)
            if map[place(tilex, (tiley + rand), mapxy[0], mapxy[1])] == '#':
                if map[place(tilex, (tiley + rand + 1), mapxy[0], mapxy[1])] == map[place(tilex, (tiley + rand - 1), mapxy[0], mapxy[1])] == '#':
                    if map[place((tilex + rand + 1), tiley, mapxy[0], mapxy[1])] == map[place((tilex + rand - 1), tiley, mapxy[0], mapxy[1])] == '"':
                        map[place(tilex, (tiley + rand), mapxy[0], mapxy[1])] = '='
    
    for tilex in range(0, mapxy[0], gapx): #same thing but horizontal
        for tiley in range(mapxy[1]):
            rand = random.randint(-1, 1)
            if map[place((tilex + rand), tiley, mapxy[0], mapxy[1])] == '#':
                if map[place((tilex + rand + 1), tiley, mapxy[0], mapxy[1])] == map[place((tilex + rand - 1), tiley, mapxy[0], mapxy[1])] == '#':
                    if map[place(tilex, (tiley + rand + 1), mapxy[0], mapxy[1])] == map[place(tilex, (tiley + rand - 1), mapxy[0], mapxy[1])] == '"':
                        map[place((tilex + rand), tiley, mapxy[0], mapxy[1])] = '='

def gen_portals(numx, numy): # genereates doors on the side of the level
    global mapxy
    global map

    for i in range(numx):
        pos = random.randint(1, mapxy[0] - 2)
        map[place(pos, 0, mapxy[0], mapxy[1])] = '='
        map[place(pos, mapxy[1] + 1, mapxy[0], mapxy[1])] = '='
    
    for i in range(numy):
        pos = random.randint(1, mapxy[1] - 2)
        map[place(0, pos, mapxy[0], mapxy[1])] = '='
        map[place(mapxy[0] + 1, pos - 1, mapxy[0], mapxy[1])] = '='

def clear_terminal(): # handles clearing the terminal
    cmd = "cls" if os.name == "nt" else "clear"
    subprocess.call(cmd, shell=True)

def printscreen(mapx, mapy, tiles): # prints screen based on input
    global mapxy
    global map
    global Health
    global Stamina
    global Mana
    global Power
    global Log

    clear_terminal()
    for y in range(mapy):
        for x in range(mapx):
            print(tiles[((y)*mapx)+x].rjust(2), end='')
        print("") # newline
    print("Health: ".rjust(10) + str(Health[0]) + "/" + str(Health[1]) + "Stamina: ".rjust(19) + str(Stamina[0]) + "/" + str(Stamina[1]) + "Mana: ".rjust(16) + str(Mana[0]) + "/" + str(Mana[1]) + "Phys/Rngd/Mgcl: ".rjust(26) + str(Power[0]) + "/" + str(Power[1]) + "/" + str(Power[2]))
    print("") #newline
    for i in Log:
        print(Log.pop())

def place(x, y, mapx, mapy): # returns a number that the item would be on the list based on xy coordinates
    global Log

    if (((y-1)*mapx) + x - 1) >= mapx * mapy:
        return ((y-1)*mapx) + x - 1501

    return ((y-1)*mapx) + x - 1

def ecalp(abs, mapx): # returns [x, y] based on an absolute coordinate
    x = abs
    y = 0

    while x >= mapx:
        x -= mapx
        y += 1
    
    return [(x + 1), (y + 1)]

def on_key_release(key): # handles player input
    global map
    global mapxy
    global creaturemap
    global playerxy
    global playprevpos
    global Health
    global Stamina
    global Mana
    global Power
    global Log

    global Enemy
    global EnemyLoc
    global EnemyHealth
    global EnemyDamage
    global EnemySpeed

    playerxy = ecalp(creaturemap.index('@'), mapxy[0])

    playprevpos = [] + playerxy
    creaturemap[place(playerxy[0], playerxy[1], mapxy[0], mapxy[1])] = map[place(playerxy[0], playerxy[1], mapxy[0], mapxy[1])] # removes you from the display

    match key:
        case Key.esc:
            return 0/0 # who needs exit()?
        case Key.right:
            playerxy[0] += 1
            moveid = 0
            Stamina[0] -= 1
        case Key.left:
            playerxy[0] -= 1
            moveid = 1
            Stamina[0] -= 1
        case Key.down:
            playerxy[1] += 1
            moveid = 2
            Stamina[0] -= 1
        case Key.up:
            playerxy[1] -= 1
            moveid = 3
            Stamina[0] -= 1
        case Key.space:
            Stamina[0] -= Stamina[0]
        case _:
            pass
    
    if any(creaturemap[place(playerxy[0], playerxy[1], mapxy[0], mapxy[1])] == enemee for enemee in enemy): # attack!
        Stamina[0] -= 5
        EnemyID = EnemyLoc.index(place(playerxy[0], playerxy[1], mapxy[0], mapxy[1]))

        EnemyHealth[EnemyID] -= Power[0]
        if EnemyHealth[EnemyID] <= 0:
            kill_enemy(EnemyID)

        playerxy = [] + playprevpos
    
    if map[place(playerxy[0], playerxy[1], mapxy[0], mapxy[1])] == '#': # if ramming into a wall, fuck go back.   
        playerxy = [] + playprevpos
        Stamina[0] += 1
    
    if map[place(playerxy[0], playerxy[1], mapxy[0], mapxy[1])] == '=': # open doors!
        map[place(playerxy[0], playerxy[1], mapxy[0], mapxy[1])] = '/'
    
    creaturemap[place(playerxy[0], playerxy[1], mapxy[0], mapxy[1])] = '@'

    if Stamina[0] <= 0:
        Stamina[0] = Stamina[1]

        if Mana[0] < Mana[1]:
            Mana[0] += Mana[3]
            if Mana[0] > Mana[1]:
                Mana[0] = Mana[1]
        
        if (Health[0] < Health[1]) and (random.randint(0, Health[3]) == 0):
            Health[0] += Health[2]
            if Health[0] > Health[1]:
                Health[0] = Health[1]
        
        Log.append("You catch your breath")
        enemy_move()
    
    printscreen(mapxy[0], mapxy[1], creaturemap)

    if Health[0] <= 0:
        for i in range(5):
            for i in range(len(map)):
                creaturemap[i] = '|'
            printscreen(mapxy[0], mapxy[1], creaturemap)
            time.sleep(0.2)
            for i in range(len(map)):
                creaturemap[i] = '/'
            printscreen(mapxy[0], mapxy[1], creaturemap)
            time.sleep(0.2)
            for i in range(len(map)):
                creaturemap[i] = '|'
            printscreen(mapxy[0], mapxy[1], creaturemap)
            time.sleep(0.2)
            for i in range(len(map)):
                creaturemap[i] = '\\'
            printscreen(mapxy[0], mapxy[1], creaturemap)
            time.sleep(0.2)
        exit()

def main(): # handling level generation
    global map
    global creaturemap
    global playerxy
    global mapxy
    global Log

    gen_box(mapxy[0], mapxy[1], 1, 1)
    for i in range(random.randint(8, 32)):              # random box generation
        boxx = random.randint(3, int(math.trunc(mapxy[0]/2)))
        boxy = random.randint(3, int(math.trunc(mapxy[1]/2)))
        boxxset = random.randint(1, (mapxy[0] - boxx))
        boxyset = random.randint(1, (mapxy[1] - boxy))
        gen_box(boxx, boxy, boxxset, boxyset)
    gen_doors(4, 4)
    gen_portals(3, 2)

    playerxy = [random.randint(1, mapxy[0] - 2), random.randint(1, mapxy[1] - 2)]

    map[place(playerxy[0], playerxy[1], mapxy[0], mapxy[1])] = '"'  # place floor on player tile

    creaturemap = [] + map
    creaturemap[place(playerxy[0], playerxy[1], mapxy[0], mapxy[1])] = '@'

    for tile in range(len(map)):
        if map[tile] == '"' and random.random() <= 0.03:
            spawn_enemy('k', tile, 3, 2, 3)

    printscreen(mapxy[0], mapxy[1], creaturemap) # print map

    with keyboard.Listener(on_release=on_key_release) as listener:
        listener.join()

main()