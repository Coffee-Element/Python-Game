import math, random, time, curses, sys

def print_screen(): # just runs the actual print screen function through the curses wrapper.
    curses.wrapper(print_screen_curses)

def print_screen_curses(screen): #prints the screen, then rolls into player input

    global Log

    screen.clear()

    mapx = -1
    mapy = -1

    try:
        for x in range(100):
            mapx += 1
            tiles[(x, 0, 0)]
    except:
        pass
    try:
        for y in range(100):
            mapy += 1
            tiles[(0, y, 0)]
    except:
        pass

    for y in range(mapy):
        for x in range(mapx):
            try:
                if (x, y, playerxyz[2]) in player_tiles_being_seen.keys():
                    screen.addstr(((tiles_critters[(x, y, playerxyz[2])]).sprite).rjust(2))
                else:
                    0/0
            except:
                try:
                    if (x, y, playerxyz[2]) in player_tiles_being_seen.keys():
                        screen.addstr(tiles_critters[(x, y, playerxyz[2])].rjust(2))
                    else:
                        0/0
                except:
                    try:
                        screen.addstr(player_tiles_have_been_seen[(x, y, playerxyz[2])].rjust(2))
                    except:
                        screen.addstr(' '.rjust(2))
            
            #try:
            #    screen.addstr(tiles_critters[(x, y, playerxyz[2])].rjust(2))
            #except:
            #    screen.addstr(tiles[(x, y, playerxyz[2])].rjust(2))
        screen.addch('\n') #newline
    for message in Log:
        screen.addstr(str(message) + ', ')
    Log = []
    screen.addch('\n')
    screen.addstr(str(round(player_hp, 2)) + "/" + str(round(player_max_hp, 2)) + " HP")

    screen.refresh()

    input(screen)

def gen_box(width, height, cornx, corny, tile): #makes a solid box
    for x in range(width):
        for y in range(height):
            tiles[x+cornx, y+corny, playerxyz[2]] = tile

def gen_ellipse(map, width, height, x, y, tilechar): #makes an ellipse or a circle
    for tile in map:
        tilex = tile[0]
        tiley = tile[1]
        tilez = tile[2]
        radius = (width + height)/4
        relativex = abs(x - tilex)
        relativey = abs(y - tiley)
        distance = math.sqrt(((relativex)**2)*(height/width) + ((relativey)**2)*(width/height))

        if distance <= radius:
            map[(tilex, tiley, tilez)] = tilechar
    return map

def search_rooms(rooms, key): #searches a list of dictionaries for a specific key, returning which index(dictionary) that key belongs to
    global Log

    for room in rooms:
        for keys in room:
            if keys == key:
                return rooms.index(room)

def genlevel(z): #runs the level generation code at a specified z level

    global playerxyz
    global tiles
    global Log
    global downstair_loc
    global upstair_loc

    tiles_gen = {}

    levx = 52
    levy = 32

    for x in range(levx):
        for y in range(levy):
            tiles_gen[(x, y, z)] = ' '

    offset = random.randint(0, 5) #generates hallways
    while offset <= levy-4:
        for x in range(levx):
            tiles_gen[x, offset, z] = '#'
            tiles_gen[x, offset+2, z] = '#'
        offset += random.randint(4, round(levy/4))
    offset = random.randint(0, 5)
    while offset <= levx-4:
        for y in range(levy):
            tiles_gen[offset, y, z] = '#'
            tiles_gen[offset+2, y, z] = '#'
        offset += random.randint(4, round(levx/4))

    junctions = []

    for tile in tiles_gen.keys(): #make junctions
        if tile[0] == 0 or tile[0] == levx - 1: #skip edges
            continue
        if tile[1] == 0 or tile[1] == levy - 1:
            continue

        junction = True
        for x in (-1, 0, 1): #detect junctions in the map
            for y in (-1, 0, 1):
                if x == 0 and y == 0:
                    continue
                if tiles_gen[(tile[0]+x, tile[1]+y, z)] != '#':
                    junction = False
                    continue
        if junction == True: #add gaps to junctions
            tiles_gen[(tile[0]+1, tile[1], z)] = ' '
            tiles_gen[(tile[0]-1, tile[1], z)] = ' '
            tiles_gen[(tile[0], tile[1]+1, z)] = ' '
            tiles_gen[(tile[0], tile[1]-1, z)] = ' '
            junctions.append(tile)

    for ellipse in range(random.randint(9, 15)): #collapse random sections
        width = random.randint(5, 13)
        height = random.randint(5, 13)
        cornx = random.randint(round(width/2), levx - round(width/2))
        corny = random.randint(round(height/2), levy - round(height/2))
        if random.randint(1, 3) != 1:
            tiles_gen = gen_ellipse(tiles_gen, width, height, cornx, corny, '#')
        else:
            tiles_gen = gen_ellipse(tiles_gen, width, height, cornx, corny, ' ')

    for tile in tiles_gen.keys(): #now ruin everything
        if random.randint(1, 4) == 1:
            y = random.randint(-2, 2)
            x = random.randint(-2, 2)
            
            if tile[0] <= 1:
                x = random.randint(0, 2)
            if tile[0] >= levx - 2:
                x = random.randint(-2, 0)

            if tile[1] <= 1:
                y = random.randint(0, 2)
            if tile[1] >= levy -2:
                y = random.randint(-2, 0)

            swap = tiles_gen[(tile[0]+x, tile[1]+y, z)]
            tiles_gen[(tile[0]+x, tile[1]+y, z)] = tiles_gen[tile]
            tile = swap
    
    for tile in tiles_gen.keys(): #border
        if tile[0] == 0 or tile[0] == levx - 1:
            tiles_gen[tile] = '#'
        if tile[1] == 0 or tile[1] == levy - 1:
            tiles_gen[tile] = '#'

    rooms = []
    roomtiles = {}
    linkedrooms = []

    for tile in tiles_gen.keys(): #define rooms
        if tile[0] <= 0 or tile[0] >= levx - 1:
            continue
        if tile[1] <= 0 or tile[1] >= levy - 1:
            continue
        if tiles_gen[tile] == '#':
            continue
        if tile in roomtiles:
            continue

        room = {}
        roomtilespending = {}
        room[tile] = tiles_gen[tile]

        while True:
            for ile in room:
                for x in (-1, 0, 1):
                    for y in (-1, 0, 1):
                        if tiles_gen[ile[0]+x, ile[1]+y, z] == ' ':
                            roomtilespending[(ile[0]+x, ile[1]+y, z)] = tiles_gen[ile[0]+x, ile[1]+y, z]
                            roomtiles[(ile[0]+x, ile[1]+y, z)] = tiles_gen[ile[0]+x, ile[1]+y, z]
            if room == roomtilespending:
                break
            room.update(roomtilespending)
        rooms.append(room)
    
    for dict in rooms: #connect rooms with doors
        for space in dict:
            if space[0] <= 1 or space[0] >= levx - 2:
                continue
            if space[1] <= 1 or space[1] >= levy - 2:
                continue
            
            if tiles_gen[(space[0]+2, space[1], z)] == ' ':
                if tiles_gen[(space[0]+2, space[1], z)] in dict:
                    break
                tiles_gen[(space[0]+1, space[1], z)] = '='
                linkedrooms.append((search_rooms(rooms, (space[0]+2, space[1], z)), search_rooms(rooms, space)))
                break
            if tiles_gen[(space[0]-2, space[1], z)] == ' ':
                if tiles_gen[(space[0]-2, space[1], z)] in dict:
                    break
                tiles_gen[(space[0]-1, space[1], z)] = '='
                linkedrooms.append((search_rooms(rooms, (space[0]-2, space[1], z)), search_rooms(rooms, space)))
                break
            if tiles_gen[(space[0], space[1]+2, z)] == ' ':
                if tiles_gen[(space[0]+2, space[1], z)] in dict:
                    break
                tiles_gen[(space[0], space[1]+1, z)] = '='
                linkedrooms.append((search_rooms(rooms, (space[0], space[1]+2, z)), search_rooms(rooms, space)))
                break
            if tiles_gen[(space[0], space[1]-2, z)] == ' ':
                if tiles_gen[(space[0]-2, space[1], z)] in dict:
                    break
                tiles_gen[(space[0], space[1]-1, z)] = '='
                linkedrooms.append((search_rooms(rooms, (space[0], space[1]-2, z)), search_rooms(rooms, space)))
                break

    for tile in tiles_gen.keys(): #random doors
        if tile[0] <= 1 or tile[0] >= levx - 2:
            continue
        if tile[1] <= 1 or tile[1] >= levy - 2:
            continue

        state = True
        for ile in (-2, -1, 0, 1, 2):
            if tiles_gen[tile[0]+ile, tile[1], z] == ' ':
                state = False
        if tiles_gen[tile[0], tile[1]+1, z] == '#' or tiles_gen[tile[0], tile[1]-1, z] == '#':
            state = False
        if state == True and random.randint(1, 8) == 1:
            tiles_gen[tile] = '='
        
        state = True
        for ile in (-2, -1, 0, 1, 2):
            if tiles_gen[tile[0], tile[1]+ile, z] == ' ':
                state = False
        if tiles_gen[tile[0]+1, tile[1], z] == '#' or tiles_gen[tile[0]-1, tile[1], z] == '#':
            state = False
        if state == True and random.randint(1, 5) == 1:
            tiles_gen[tile] = '='


    groups = []
    assigned_rooms = []

    while True:
        group = []
        for pair in linkedrooms:

            room_assigned = False

            for room_id in pair:
                for room_id2 in assigned_rooms:
                    if room_id == room_id2:
                        room_assigned = True

            if room_assigned == True:
                continue

            if group == []:
                group = pair

            for room_id in pair:
                for room_id2 in group:
                    if room_id == room_id2:
                        group += pair
                        assigned_rooms.append(room_id)

        if group == []:
            break

        group = list(set(group))
        groups.append(group)
    
    rooms_stairs = random.choice(groups)

    room_upstair = rooms[random.choice(rooms_stairs)]
    room_downstair = rooms[random.choice(rooms_stairs)]
    
    tile_upstair = random.choice(list(room_upstair.keys()))
    tile_downstair = random.choice(list(room_downstair.keys()))
    while tile_upstair == tile_downstair:
        tile_downstair = random.choice(list(room_downstair.keys()))

    tiles_gen[tile_upstair] = '<'
    tiles_gen[tile_downstair] = '>'

    if z == 0:
        playerxyz = list(tile_upstair)

    upstair_loc[z] = tile_upstair
    downstair_loc[z] = tile_downstair

    for spot in tiles_gen:
        if tiles_gen[spot] == ' ' and random.randint(1, int((1.05**z)*10)) == 1:
            tiles_critters[spot] = enemy()
            tiles_critters[spot].xyz = spot
            health = float((1.05 ** (-z)) * random.choice([0.33, 0.33, 0.66, 0.66, 0.66, 1, 1, 1, 1, 1, 1, 1, 1.33, 1.33, 1.33, 1.66, 2, 3]))
            tiles_critters[spot].health = health
            tiles_critters[spot].current_health = health
            tiles_critters[spot].damage = float((1.05 ** (-z)) * 0.4 * random.choice([0.33, 0.33, 0.66, 0.66, 0.66, 1, 1, 1, 1, 1, 1, 1, 1.33, 1.33, 1.33, 1.66, 2, 3]))

    tiles.update(tiles_gen) #apply changes

def genlevelellipse(z): #for testing the ellipse generation code
    global tiles
    global Log

    tiles_gen = {}

    levx = 52
    levy = 32

    for x in range(levx):
        for y in range(levy):
            tiles_gen[(x, y, z)] = ' '
    
    tiles_gen = gen_ellipse(tiles_gen, 25, 15, 20, 20, '#')

    tiles.update(tiles_gen) #apply changes

def move(current, destination): #moves a critter from one position to another if the destination tile is valid
    global Log
    global player_hp

    try:
        tiles_critters[destination]
        if tiles_critters[current] == '@':
            tiles_critters[destination].hit(player_dmg)
            Log.append("Your blow deals " + str(round(player_dmg, 1)) + " damage")
        if tiles_critters[destination] == '@':
            player_hp -= tiles_critters[current].damage
        return
    except:
        pass

    if (tiles[destination] == ' ') or (tiles[destination] == '<') or (tiles[destination] == '>') or (tiles[destination] == '/'):
        tiles_critters[destination] = tiles_critters[tuple(current)]
        del tiles_critters[tuple(current)]
        return True
    if tiles[destination] == '=':
        tiles[destination] = '/'

def do_I_see(location, destination): #returns what tiles in that line can be seen (stops at walls and closed doors)
    global Log

    slopex = (destination[0] - location[0])/50
    slopey = (destination[1] - location[1])/50

    x = 0
    y = 0

    tiles_in_line = {}

    for i in range(52):
        x += slopex
        y += slopey

        try:
            tiles_in_line.update({(math.ceil(location[0] + x), math.ceil(location[1] + y), location[2]) : tiles[math.ceil(location[0] + x), math.ceil(location[1] + y), location[2]]})
            tiles_in_line.update({(math.floor(location[0] + x), math.floor(location[1] + y), location[2]) : tiles[math.floor(location[0] + x), math.floor(location[1] + y), location[2]]})
        except:
            try:
                tiles_in_line.update({(math.ceil(location[0] + x), math.ceil(location[1] + y), location[2]) : tiles[math.ceil(location[0] + x), math.ceil(location[1] + y), location[2]]})
            except:
                try:
                    tiles_in_line.update({(math.floor(location[0] + x), math.floor(location[1] + y), location[2]) : tiles[math.floor(location[0] + x), math.floor(location[1] + y), location[2]]})
                except:
                    pass

    see = True

    tiles_seen = {}
    tiles_seen.update(tiles_in_line)

    for tile in tiles_in_line:
        if see == False:
            tiles_seen.pop(tile)
        if tiles[tile] == '#' or tiles[tile] == '=':
            see = False

    return tiles_seen # return tiles that are seen

class enemy:
    sprite = 'k'
    xyz = (0, 0, 0)
    health = float(1)
    current_health = health
    damage = 1

    def hit(self, hit):
        global Log
        global xp

        self.current_health -= hit
        if self.current_health <= 0:
            xp += round((self.damage + self.health)/2)
            Log.append("You are awarded with " + str(round(((self.damage * 1.5) + self.health)/2)) + " exp")
            del tiles_critters[self.xyz]

    def boogie(self):
        line = do_I_see(self.xyz, playerxyz)
        i = 0

        end_dict = {}
        for item in line:
            end_dict.update({item : line[item]})
        line = {}
        line.update(end_dict)

        for item in line:
            i += 1
            if i >= 2:
                the_chosen_one = item
                if the_chosen_one != self.xyz:
                    break
        
        try:
            tiles_critters[the_chosen_one]
            movement = False
        except:
            movement = True

        if playerxyz in line.keys():
            move(self.xyz, the_chosen_one)
            if tiles[the_chosen_one] != '#' and tiles[the_chosen_one] != '=' and movement == True:
                self.xyz = tuple(the_chosen_one)

def input(screen): #handles input detection using curses
    global playerxyz
    global player_tiles_being_seen
    global player_tiles_have_been_seen
    global player_hp
    global player_max_hp
    global player_regen
    global player_dmg
    global xp

    player_hp += player_hp * player_regen
    if player_hp >= player_max_hp:
        player_hp = player_max_hp

    loop = True

    if xp >= player_max_hp:
        Log.append("You level up!")
        player_max_hp += round(0.2*player_max_hp)
        player_dmg += round((0.2*player_dmg), 1)
        xp -= player_max_hp

    while loop == True:
        key = screen.getch()
        loop = False

        # Log.append(key)

        playerxyz = tuple(playerxyz)

        match key:
            case _ if key == 27: # escape
                return

            case _ if key == 49: # down left, num 1
                move(playerxyz, (playerxyz[0]-1, playerxyz[1]+1, playerxyz[2]))
                playerxyz = [key for key, val in tiles_critters.items() if val == '@'][0]

            case _ if key == 50: # down, num 2
                move(playerxyz, (playerxyz[0], playerxyz[1]+1, playerxyz[2]))
                playerxyz = [key for key, val in tiles_critters.items() if val == '@'][0]

            case _ if key == 51: # down right, num 3
                move(playerxyz, (playerxyz[0]+1, playerxyz[1]+1, playerxyz[2]))
                playerxyz = [key for key, val in tiles_critters.items() if val == '@'][0]

            case _ if key == 52: # left, num 4
                move(playerxyz, (playerxyz[0]-1, playerxyz[1], playerxyz[2]))
                playerxyz = [key for key, val in tiles_critters.items() if val == '@'][0]

            case _ if key == 53: # wait, num 5
                pass

            case _ if key == 54: # right, num 6
                move(playerxyz, (playerxyz[0]+1, playerxyz[1], playerxyz[2]))
                playerxyz = [key for key, val in tiles_critters.items() if val == '@'][0]

            case _ if key == 55: # up left, num 7
                move(playerxyz, (playerxyz[0]-1, playerxyz[1]-1, playerxyz[2]))
                playerxyz = [key for key, val in tiles_critters.items() if val == '@'][0]

            case _ if key == 56: # up, num 8
                move(playerxyz, (playerxyz[0], playerxyz[1]-1, playerxyz[2]))
                playerxyz = [key for key, val in tiles_critters.items() if val == '@'][0]

            case _ if key == 57: # up right, num 9
                move(playerxyz, (playerxyz[0]+1, playerxyz[1]-1, playerxyz[2]))
                playerxyz = [key for key, val in tiles_critters.items() if val == '@'][0]

            case _ if key == 60 and tiles[playerxyz] == '<': # < to move upstairs
                previous_pos = playerxyz
                playerxyz = list(playerxyz)
                playerxyz[2] += 1
                playerxyz[0] = downstair_loc[playerxyz[2]][0]
                playerxyz[1] = downstair_loc[playerxyz[2]][1]
                Log.append("you travel upwards, now " + str(playerxyz[2] * -1) + " stratums deep.")

                playerxyz = tuple(playerxyz)
                move(previous_pos, playerxyz)

                try:
                    tiles[0, 0, playerxyz[2] + 1]
                except:
                    genlevel(playerxyz[2] + 1)

            case _ if key == 62 and tiles[playerxyz] == '>': # > to move downstairs
                previous_pos = playerxyz
                playerxyz = list(playerxyz)
                playerxyz[2] -= 1
                playerxyz[0] = upstair_loc[playerxyz[2]][0]
                playerxyz[1] = upstair_loc[playerxyz[2]][1]
                Log.append("you travel deeper, now " + str(playerxyz[2] * -1) + " stratums deep.")

                playerxyz = tuple(playerxyz)
                move(previous_pos, playerxyz)

                try:
                    tiles[0, 0, playerxyz[2] - 1]
                except:
                    genlevel(playerxyz[2] - 1)

            case _ :
                loop = True
    
    player_tiles_being_seen = {}

    for tile in tiles:
        if tile[2] != playerxyz[2]:
            continue
        #if tile[0] == 0 or tile[0] == 51 or tile[1] == 0 or tile[1] == 31:
        player_tiles_being_seen.update(do_I_see(playerxyz, tile))
    
    for see_x in (-1, 0, 1):
        for see_y in (-1, 0, 1):
            player_tiles_being_seen.update({(playerxyz[0]+see_x, playerxyz[1]+see_y, playerxyz[2]) : tiles[(playerxyz[0]+see_x, playerxyz[1]+see_y, playerxyz[2])]})

    player_tiles_have_been_seen.update(player_tiles_being_seen)

    tiles_critters_temp = {}
    tiles_critters_temp.update(tiles_critters)
    for critter in tiles_critters_temp:
        if critter == playerxyz:
            continue
        tiles_critters[critter].boogie()

    if player_hp <= 0:
        return

    print_screen()
    
def setup(): #runs the setup code, like declaring variables and generating 3 levels
    global stdscr
    stdscr = curses.initscr()
    curses.resize_term(40, 156)
    stdscr.keypad(True)
    curses.cbreak()
    curses.nl()
    sys.setrecursionlimit(15000)

    global tiles
    global tiles_critters
    global Log
    global playerxyz
    global downstair_loc
    global upstair_loc
    global player_tiles_being_seen
    global player_tiles_have_been_seen
    global player_dmg
    global player_hp
    global player_max_hp
    global player_regen
    global xp

    xp = 0
    player_hp = 10
    player_max_hp = 10
    player_regen = 0.01
    player_dmg = 0.5
    tiles = {}
    tiles_critters = {}
    Log = []
    playerxyz = list([0, 0, 0])
    downstair_loc = {}
    upstair_loc = {}
    player_tiles_being_seen = {}
    player_tiles_have_been_seen = {}

    start = time.time()
    genlevel(playerxyz[2]+1)
    genlevel(playerxyz[2])
    genlevel(playerxyz[2]-1)
    end = time.time()

    Log.append(str(round((end-start)*1000, 2)) + " milliseconds to generate 3 levels")

    tiles_critters[tuple(playerxyz)] = '@'

    for tile in tiles:
        if tile[2] != playerxyz[2]:
            continue
        #if tile[0] == 0 or tile[0] == 51 or tile[1] == 0 or tile[1] == 31:
        player_tiles_being_seen.update(do_I_see(playerxyz, tile))

    for see_x in (-1, 0, 1):
        for see_y in (-1, 0, 1):
            player_tiles_being_seen.update({(playerxyz[0]+see_x, playerxyz[1]+see_y, playerxyz[2]) : tiles[(playerxyz[0]+see_x, playerxyz[1]+see_y, playerxyz[2])]})
    
    player_tiles_have_been_seen.update(player_tiles_being_seen)

    print_screen()

def main():
    setup()

main()