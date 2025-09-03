from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
from OpenGL.GLUT.fonts import GLUT_BITMAP_HELVETICA_18
import math
import random
import time

# Game constants
MAZE_SIZE = 15
CELL_SIZE = 40
WALL_HEIGHT = 60
PLAYER_HEIGHT = 20
CAMERA_HEIGHT = 80

# Game state variables
playerPosition = [1 * CELL_SIZE, PLAYER_HEIGHT, 1 * CELL_SIZE]
playerAngle = 0
movementSpeed = 3
gameStartTime = time.time()
gameScore = 0
gameWon = False
gameOver = False
hasKey = False
coinsCollected = 0
totalCoins = 5
playerHealth = 100
maxHealth = 100
hasShield = False
flashlightOn = True
gameLevel = 1

# Camera settings
camera_distance = 100
camera_height = 80

# Animation variables
animationTime = 0
playerBob = 0
torchFlicker = 0

# Enhanced Maze layout (1 = wall, 0 = path, 2 = exit, 3 = key, 4 = coin, 5 = health potion, 6 = enemy, 7 = torch, 8 = treasure, 9 = shield)
maze = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,7,1,0,0,0,0,0,1,0,0,4,1],
    [1,0,1,0,1,0,1,1,1,0,1,0,1,5,1],
    [1,0,1,0,0,0,1,6,0,0,0,0,1,0,1],
    [1,0,1,1,1,0,1,0,1,1,1,7,1,0,1],
    [1,5,0,0,0,0,1,0,0,0,1,0,0,0,1],
    [1,1,1,0,1,0,0,0,1,0,1,1,1,8,1],
    [1,4,0,0,1,0,1,0,1,0,0,0,0,0,1],
    [1,0,1,7,1,0,1,6,1,1,1,0,1,4,1],
    [1,0,1,0,0,0,1,0,0,0,0,0,1,0,1],
    [1,0,1,1,1,0,1,1,1,0,1,0,1,9,1],
    [1,0,0,0,0,0,0,0,0,0,1,0,0,0,1],
    [1,0,1,6,1,1,1,0,1,0,1,1,1,3,1],
    [1,4,1,0,0,0,0,0,1,0,0,0,0,2,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
]

# Game objects
coins = []
healthPotions = []
torches = []
treasures = []
enemies = []
shields = []
key_position = None
exit_position = None

def initializeGame():
    global coins, healthPotions, torches, treasures, enemies, shields
    global key_position, exit_position, gameStartTime, animationTime
    coins = []
    healthPotions = []
    torches = []
    treasures = []
    enemies = []
    shields = []
    gameStartTime = time.time()
    animationTime = 0
    
    # Find objects from maze
    for i in range(MAZE_SIZE):
        for j in range(MAZE_SIZE):
            if maze[i][j] == 4:  # Coin
                coins.append([j * CELL_SIZE, PLAYER_HEIGHT, i * CELL_SIZE, True])
            elif maze[i][j] == 3:  # Key
                key_position = [j * CELL_SIZE, PLAYER_HEIGHT, i * CELL_SIZE]
            elif maze[i][j] == 2:  # Exit
                exit_position = [j * CELL_SIZE, PLAYER_HEIGHT, i * CELL_SIZE]
            elif maze[i][j] == 5:  # Health potion
                healthPotions.append([j * CELL_SIZE, PLAYER_HEIGHT, i * CELL_SIZE, True])
            elif maze[i][j] == 6:  # Enemy
                enemies.append([j * CELL_SIZE, PLAYER_HEIGHT, i * CELL_SIZE, True, 0])  # x,y,z,alive,rotation
            elif maze[i][j] == 7:  # Torch
                torches.append([j * CELL_SIZE, WALL_HEIGHT-10, i * CELL_SIZE])
            elif maze[i][j] == 8:  # Treasure
                treasures.append([j * CELL_SIZE, PLAYER_HEIGHT, i * CELL_SIZE, True])
            elif maze[i][j] == 9:  # Shield
                shields.append([j * CELL_SIZE, PLAYER_HEIGHT, i * CELL_SIZE, True])

def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for char in text:
        glutBitmapCharacter(font, ord(char))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def drawWall(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    
    # Main wall - stone color with variation
    wall_variation = math.sin(x * 0.1) * 0.1 + math.cos(z * 0.1) * 0.1
    glColor3f(0.4 + wall_variation, 0.35 + wall_variation, 0.3 + wall_variation)
    glPushMatrix()
    glScalef(CELL_SIZE, WALL_HEIGHT, CELL_SIZE)
    glutSolidCube(1)
    glPopMatrix()
    
    # Stone texture details - darker stones
    glColor3f(0.25, 0.2, 0.15)
    for i in range(3):
        for j in range(2):
            glPushMatrix()
            offset_x = (i - 1) * CELL_SIZE/4
            offset_y = (j - 0.5) * WALL_HEIGHT/3
            glTranslatef(offset_x, offset_y, CELL_SIZE/2 + 1)
            glScalef(CELL_SIZE/8, WALL_HEIGHT/10, 2)
            glutSolidCube(1)
            glPopMatrix()
    
    # Moss on walls - green patches
    if random.random() < 0.3:
        glColor3f(0.1, 0.4, 0.1)
        glPushMatrix()
        glTranslatef(random.uniform(-CELL_SIZE/3, CELL_SIZE/3), 
                    random.uniform(-WALL_HEIGHT/3, WALL_HEIGHT/3), 
                    CELL_SIZE/2 + 2)
        glScalef(CELL_SIZE/6, WALL_HEIGHT/8, 1)
        glutSolidCube(1)
        glPopMatrix()
    
    glPopMatrix()

def drawFloor():
    # Textured stone floor
    for i in range(-MAZE_SIZE, MAZE_SIZE):
        for j in range(-MAZE_SIZE, MAZE_SIZE):
            # Alternating floor tiles
            color_variation = 0.1 if (i + j) % 2 == 0 else 0.0
            glColor3f(0.15 + color_variation, 0.15 + color_variation, 0.2 + color_variation)
            glBegin(GL_QUADS)
            x1, x2 = i * CELL_SIZE, (i + 1) * CELL_SIZE
            z1, z2 = j * CELL_SIZE, (j + 1) * CELL_SIZE
            glVertex3f(x1, -5, z1)
            glVertex3f(x2, -5, z1)
            glVertex3f(x2, -5, z2)
            glVertex3f(x1, -5, z2)
            glEnd()

def drawPlayer():
    global playerBob, animationTime
    
    # Calculate walking animation
    playerBob = math.sin(animationTime * 8) * 2
    
    glPushMatrix()
    glTranslatef(playerPosition[0], playerPosition[1] + playerBob, playerPosition[2])
    glRotatef(playerAngle, 0, 1, 0)
    
    # Body - adventurer outfit
    glPushMatrix()
    glScalef(1, 1.5, 1)
    glColor3f(0.2, 0.5, 0.2)  # Forest green outfit
    glutSolidCube(15)
    glPopMatrix()
    
    # Belt
    glPushMatrix()
    glTranslatef(0, -5, 0)
    glColor3f(0.4, 0.2, 0.1)  # Brown belt
    glScalef(1.2, 0.3, 1.2)
    glutSolidCube(15)
    glPopMatrix()
    
    # Head
    glPushMatrix()
    glTranslatef(0, 20, 0)
    glColor3f(1, 0.8, 0.6)  # Skin color
    glutSolidSphere(8, 10, 10)
    glPopMatrix()
    
    # Hat
    glPushMatrix()
    glTranslatef(0, 28, 0)
    glColor3f(0.3, 0.15, 0.0)  # Brown hat
    glutSolidCone(10, 8, 8, 8)
    glPopMatrix()
    
    # Eyes
    glColor3f(0, 0, 0)
    glPushMatrix()
    glTranslatef(-3, 22, 6)
    glutSolidSphere(1, 5, 5)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(3, 22, 6)
    glutSolidSphere(1, 5, 5)
    glPopMatrix()
    
    # Arms
    glColor3f(1, 0.8, 0.6)
    glPushMatrix()
    glTranslatef(-12, 5, 0)
    glRotatef(math.sin(animationTime * 6) * 20, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 3, 3, 15, 8, 8)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(12, 5, 0)
    glRotatef(-math.sin(animationTime * 6) * 20, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 3, 3, 15, 8, 8)
    glPopMatrix()
    
    glPopMatrix()

def drawKey():
    if key_position and not hasKey:
        glPushMatrix()
        glTranslatef(key_position[0], key_position[1] + 10, key_position[2])
        glRotatef(glutGet(GLUT_ELAPSED_TIME) * 0.1, 0, 1, 0)
        
        # Floating animation
        float_offset = math.sin(glutGet(GLUT_ELAPSED_TIME) * 0.005) * 3
        glTranslatef(0, float_offset, 0)
        
        # Key handle - ornate golden key
        glColor3f(1, 0.8, 0.1)
        glPushMatrix()
        glScalef(10, 3, 10)
        glutSolidTorus(0.2, 0.6, 12, 20)
        glPopMatrix()
        
        # Key shaft
        glPushMatrix()
        glTranslatef(8, 0, 0)
        glRotatef(90, 0, 0, 1)
        glColor3f(0.9, 0.7, 0.1)
        gluCylinder(gluNewQuadric(), 2, 2, 18, 8, 8)
        glPopMatrix()
        
        # Key teeth - more elaborate
        glColor3f(0.8, 0.6, 0.1)
        for i in range(3):
            glPushMatrix()
            glTranslatef(22, -4 + i * 2, 0)
            glScalef(3 + i, 1, 2)
            glutSolidCube(1)
            glPopMatrix()
        
        # Key glow effect
        glColor4f(1, 1, 0, 0.3)
        glPushMatrix()
        glScalef(1.5, 1.5, 1.5)
        glutSolidSphere(12, 16, 16)
        glPopMatrix()
        
        glPopMatrix()

def drawCoins():
    for coin in coins:
        if coin[3]:
            glPushMatrix()
            glTranslatef(coin[0], coin[1] + 8, coin[2])
            
            # Spinning and floating
            glRotatef(glutGet(GLUT_ELAPSED_TIME) * 0.3, 0, 1, 0)
            float_offset = math.sin(glutGet(GLUT_ELAPSED_TIME) * 0.008 + coin[0]) * 2
            glTranslatef(0, float_offset, 0)
            
            # Main coin
            glColor3f(1, 0.8, 0.2)
            glPushMatrix()
            glScalef(8, 2, 8)
            gluCylinder(gluNewQuadric(), 1, 1, 1, 16, 1)
            glPopMatrix()
            
            # Coin details
            glColor3f(0.9, 0.7, 0.1)
            glPushMatrix()
            glTranslatef(0, 2.1, 0)
            glScalef(6, 1, 6)
            gluCylinder(gluNewQuadric(), 1, 1, 0.1, 12, 1)
            glPopMatrix()
            
            # Sparkle effect
            if int(glutGet(GLUT_ELAPSED_TIME) * 0.01) % 60 < 30:
                glColor4f(1, 1, 0.5, 0.7)
                glPushMatrix()
                glTranslatef(0, 0, 0)
                glutSolidSphere(12, 8, 8)
                glPopMatrix()
            
            glPopMatrix()

def drawHealthPotions():
    for potion in healthPotions:
        if potion[3]:
            glPushMatrix()
            glTranslatef(potion[0], potion[1] + 5, potion[2])
            
            # Gentle bobbing
            bob_offset = math.sin(glutGet(GLUT_ELAPSED_TIME) * 0.003 + potion[0]) * 1.5
            glTranslatef(0, bob_offset, 0)
            
            # Bottle
            glColor3f(0.8, 0.2, 0.2)  # Red glass
            glPushMatrix()
            gluCylinder(gluNewQuadric(), 4, 3, 12, 12, 8)
            glPopMatrix()
            
            # Cork
            glPushMatrix()
            glTranslatef(0, 12, 0)
            glColor3f(0.4, 0.2, 0.1)
            gluCylinder(gluNewQuadric(), 3.5, 3.5, 3, 8, 8)
            glPopMatrix()
            
            # Healing glow
            glColor4f(1, 0.3, 0.3, 0.4)
            glPushMatrix()
            glutSolidSphere(8, 12, 12)
            glPopMatrix()
            
            glPopMatrix()

def drawTorches():
    global torchFlicker
    torchFlicker = math.sin(glutGet(GLUT_ELAPSED_TIME) * 0.02) * 0.3 + 0.7
    
    for torch in torches:
        glPushMatrix()
        glTranslatef(torch[0], torch[1], torch[2])
        
        # Torch handle
        glColor3f(0.4, 0.2, 0.1)
        glPushMatrix()
        glRotatef(90, 1, 0, 0)
        gluCylinder(gluNewQuadric(), 2, 2, 25, 8, 8)
        glPopMatrix()
        
        # Flame
        glPushMatrix()
        glTranslatef(0, 5, 0)
        flame_scale = torchFlicker
        glScalef(flame_scale, flame_scale * 1.5, flame_scale)
        
        # Inner flame
        glColor3f(1, 1, 0.3)
        glutSolidSphere(4, 8, 8)
        
        # Outer flame
        glColor4f(1, 0.3, 0, 0.6)
        glutSolidSphere(6, 8, 8)
        glPopMatrix()
        
        glPopMatrix()

def drawTreasures():
    for treasure in treasures:
        if treasure[3]:
            glPushMatrix()
            glTranslatef(treasure[0], treasure[1] + 3, treasure[2])
            
            # Treasure chest
            glColor3f(0.4, 0.2, 0.1)  # Brown chest
            glPushMatrix()
            glScalef(12, 8, 10)
            glutSolidCube(1)
            glPopMatrix()
            
            # Gold trim
            glColor3f(1, 0.8, 0.2)
            glPushMatrix()
            glTranslatef(0, 0, 5.5)
            glScalef(13, 2, 1)
            glutSolidCube(1)
            glPopMatrix()
            
            # Lock
            glPushMatrix()
            glTranslatef(0, -2, 5.5)
            glColor3f(0.6, 0.6, 0.3)
            glutSolidSphere(2, 8, 8)
            glPopMatrix()
            
            # Treasure glow
            if int(glutGet(GLUT_ELAPSED_TIME) * 0.005) % 120 < 60:
                glColor4f(1, 1, 0.3, 0.3)
                glPushMatrix()
                glutSolidSphere(15, 12, 12)
                glPopMatrix()
            
            glPopMatrix()

def drawEnemies():
    for enemy in enemies:
        if enemy[3]:  # If alive
            glPushMatrix()
            glTranslatef(enemy[0], enemy[1] + 5, enemy[2])
            
            # Enemy rotation
            enemy[4] += 2  # Slow rotation
            glRotatef(enemy[4], 0, 1, 0)
            
            # Enemy body - menacing red creature
            glColor3f(0.8, 0.1, 0.1)
            glPushMatrix()
            glScalef(1.2, 1.8, 1.2)
            glutSolidCube(12)
            glPopMatrix()
            
            # Spikes
            glColor3f(0.6, 0.05, 0.05)
            for i in range(8):
                glPushMatrix()
                angle = i * 45
                glRotatef(angle, 0, 1, 0)
                glTranslatef(8, 5, 0)
                glutSolidCone(2, 8, 6, 6)
                glPopMatrix()
            
            # Glowing eyes
            glColor3f(1, 0, 0)
            glPushMatrix()
            glTranslatef(-3, 8, 8)
            glutSolidSphere(2, 6, 6)
            glPopMatrix()
            glPushMatrix()
            glTranslatef(3, 8, 8)
            glutSolidSphere(2, 6, 6)
            glPopMatrix()
            
            # Menacing aura
            glColor4f(0.8, 0, 0, 0.2)
            glPushMatrix()
            glScalef(1.5, 1.5, 1.5)
            glutSolidSphere(12, 12, 12)
            glPopMatrix()
            
            glPopMatrix()

def drawShields():
    for shield in shields:
        if shield[3]:
            glPushMatrix()
            glTranslatef(shield[0], shield[1] + 8, shield[2])
            glRotatef(glutGet(GLUT_ELAPSED_TIME) * 0.05, 0, 1, 0)
            
            # Shield body
            glColor3f(0.7, 0.7, 0.8)  # Silver
            glPushMatrix()
            glScalef(10, 12, 2)
            glutSolidSphere(1, 12, 8)
            glPopMatrix()
            
            # Shield boss (center)
            glColor3f(1, 0.8, 0.2)  # Gold center
            glPushMatrix()
            glTranslatef(0, 0, 1)
            glutSolidSphere(3, 8, 8)
            glPopMatrix()
            
            # Shield rim
            glColor3f(0.5, 0.5, 0.6)
            glPushMatrix()
            glScalef(11, 13, 1)
            glutSolidTorus(0.1, 1, 16, 32)
            glPopMatrix()
            
            glPopMatrix()

def drawExit():
    if exit_position:
        glPushMatrix()
        glTranslatef(exit_position[0], WALL_HEIGHT/2, exit_position[2])
        
        # Magical portal frame
        glColor3f(0.3, 0.1, 0.4)  # Dark purple frame
        glPushMatrix()
        glScalef(CELL_SIZE - 5, WALL_HEIGHT, 8)
        glutSolidCube(1)
        glPopMatrix()
        
        # Portal energy
        if hasKey:
            # Active portal - swirling energy
            glColor4f(0.2, 0.8, 1, 0.6)  # Bright blue energy
            for i in range(5):
                glPushMatrix()
                glRotatef(glutGet(GLUT_ELAPSED_TIME) * 0.1 + i * 72, 0, 0, 1)
                glTranslatef(CELL_SIZE/4, 0, 2)
                glutSolidSphere(3, 8, 8)
                glPopMatrix()
            
            # Portal center
            glColor4f(1, 1, 1, 0.8)
            glPushMatrix()
            glutSolidSphere(CELL_SIZE/3, 16, 16)
            glPopMatrix()
        else:
            # Inactive portal - dark with red barrier
            glColor4f(0.8, 0.1, 0.1, 0.5)
            glPushMatrix()
            glutSolidSphere(CELL_SIZE/4, 12, 12)
            glPopMatrix()
        
        # Runes around portal
        glColor3f(0.7, 0.3, 0.8)
        for i in range(8):
            glPushMatrix()
            angle = i * 45
            glRotatef(angle, 0, 0, 1)
            glTranslatef(CELL_SIZE/2, 0, 3)
            glRotatef(glutGet(GLUT_ELAPSED_TIME) * 0.05, 0, 0, 1)
            glutSolidCube(4)
            glPopMatrix()
        
        glPopMatrix()

def drawMaze():
    for i in range(MAZE_SIZE):
        for j in range(MAZE_SIZE):
            if maze[i][j] == 1:  # Wall
                drawWall(j * CELL_SIZE, WALL_HEIGHT/2, i * CELL_SIZE)

def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(60, 1.25, 0.1, 2000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    
    # Dynamic camera with slight sway
    sway = math.sin(animationTime * 2) * 2
    angle_rad = math.radians(playerAngle)
    camera_x = playerPosition[0] - math.sin(angle_rad) * camera_distance + sway
    camera_z = playerPosition[2] - math.cos(angle_rad) * camera_distance
    camera_y = playerPosition[1] + camera_height + playerBob * 0.5
    
    gluLookAt(
        camera_x, camera_y, camera_z,
        playerPosition[0], playerPosition[1] + 20, playerPosition[2],
        0, 1, 0
    )

def checkCollision(newX, newZ):
    maze_x = int((newX + CELL_SIZE/2) / CELL_SIZE)
    maze_z = int((newZ + CELL_SIZE/2) / CELL_SIZE)
    
    if maze_x < 0 or maze_x >= MAZE_SIZE or maze_z < 0 or maze_z >= MAZE_SIZE:
        return True
    
    return maze[maze_z][maze_x] == 1

def checkCollectibles():
    global hasKey, coinsCollected, gameScore, playerHealth, hasShield
    
    # Check key collection
    if key_position and not hasKey:
        dist = math.sqrt((playerPosition[0] - key_position[0])**2 + 
                        (playerPosition[2] - key_position[2])**2)
        if dist < 20:
            hasKey = True
            gameScore += 50
            print("Ancient key acquired! The portal awaits...")
    
    # Check coin collection
    for coin in coins:
        if coin[3]:
            dist = math.sqrt((playerPosition[0] - coin[0])**2 + 
                            (playerPosition[2] - coin[2])**2)
            if dist < 15:
                coin[3] = False
                coinsCollected += 1
                gameScore += 15
                print(f"Gold coin collected! Total: {coinsCollected}")
    
    # Check health potions
    for potion in healthPotions:
        if potion[3]:
            dist = math.sqrt((playerPosition[0] - potion[0])**2 + 
                            (playerPosition[2] - potion[2])**2)
            if dist < 15:
                potion[3] = False
                playerHealth = min(maxHealth, playerHealth + 30)
                gameScore += 20
                print(f"Health restored! Health: {playerHealth}")
    
    # Check treasures
    for treasure in treasures:
        if treasure[3]:
            dist = math.sqrt((playerPosition[0] - treasure[0])**2 + 
                            (playerPosition[2] - treasure[2])**2)
            if dist < 18:
                treasure[3] = False
                gameScore += 100
                print("Treasure chest opened! +100 points!")
    
    # Check shields
    for shield in shields:
        if shield[3]:
            dist = math.sqrt((playerPosition[0] - shield[0])**2 + 
                            (playerPosition[2] - shield[2])**2)
            if dist < 15:
                shield[3] = False
                hasShield = True
                gameScore += 30
                print("Magical shield acquired! You are protected!")
    
    # Check enemy encounters
    for enemy in enemies:
        if enemy[3]:  # If alive
            dist = math.sqrt((playerPosition[0] - enemy[0])**2 + 
                            (playerPosition[2] - enemy[2])**2)
            if dist < 20:
                if hasShield:
                    enemy[3] = False  # Defeat enemy with shield
                    hasShield = False  # Shield breaks
                    gameScore += 50
                    print("Enemy defeated with shield! Shield destroyed.")
                else:
                    playerHealth -= 25
                    gameScore = max(0, gameScore - 20)
                    print(f"Enemy attack! Health: {playerHealth}")
                    if playerHealth <= 0:
                        global gameOver
                        gameOver = True

def checkWinCondition():
    global gameWon, gameOver
    if exit_position and hasKey:
        dist = math.sqrt((playerPosition[0] - exit_position[0])**2 + 
                        (playerPosition[2] - exit_position[2])**2)
        if dist < 25:
            gameWon = True
            gameOver = True
            elapsed_time = time.time() - gameStartTime
            time_bonus = max(0, 300 - int(elapsed_time))
            health_bonus = playerHealth * 2
            global gameScore
            gameScore += time_bonus + health_bonus + (coinsCollected * 15)
            print("VICTORY! You've escaped the dungeon!")

def keyboardListener(key, x, y):
    global playerPosition, playerAngle, flashlightOn, animationTime
    
    if gameOver:
        if key == b'r' or key == b'R':
            resetGame()
        return
    
    angle_rad = math.radians(playerAngle)
    newX, newZ = playerPosition[0], playerPosition[2]
    moved = False
    
    if key == b'w' or key == b'W':
        newX += math.sin(angle_rad) * movementSpeed
        newZ += math.cos(angle_rad) * movementSpeed
        moved = True
    elif key == b's' or key == b'S':
        newX -= math.sin(angle_rad) * movementSpeed
        newZ -= math.cos(angle_rad) * movementSpeed
        moved = True
    elif key == b'a' or key == b'A':
        newX += math.cos(angle_rad) * movementSpeed
        newZ -= math.sin(angle_rad) * movementSpeed
        moved = True
    elif key == b'd' or key == b'D':
        newX -= math.cos(angle_rad) * movementSpeed
        newZ += math.sin(angle_rad) * movementSpeed
        moved = True
    elif key == b'f' or key == b'F':
        flashlightOn = not flashlightOn
        print("Flashlight", "ON" if flashlightOn else "OFF")
    
    # Update animation time when moving
    if moved:
        animationTime += 0.3
    
    # Check collision before moving
    if not checkCollision(newX, playerPosition[2]):
        playerPosition[0] = newX
    if not checkCollision(playerPosition[0], newZ):
        playerPosition[2] = newZ
    
    checkCollectibles()
    checkWinCondition()
    glutPostRedisplay()

def specialKeyListener(key, x, y):
    global playerAngle
    
    if gameOver:
        return
    
    if key == GLUT_KEY_LEFT:
        playerAngle -= 5
    elif key == GLUT_KEY_RIGHT:
        playerAngle += 5
    
    glutPostRedisplay()

def resetGame():
    global playerPosition, playerAngle, gameStartTime, gameScore, gameWon, gameOver
    global hasKey, coinsCollected, playerHealth, hasShield, flashlightOn, animationTime
    playerPosition = [1 * CELL_SIZE, PLAYER_HEIGHT, 1 * CELL_SIZE]
    playerAngle = 0
    gameStartTime = time.time()
    gameScore = 0
    gameWon = False
    gameOver = False
    hasKey = False
    coinsCollected = 0
    playerHealth = 100
    hasShield = False
    flashlightOn = True
    animationTime = 0
    initializeGame()

def display():
    global animationTime
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glClearColor(0.05, 0.05, 0.15, 1.0)  # Dark dungeon atmosphere
    
    setupCamera()
    
    # Enhanced lighting system
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_LIGHT1)  # Additional torch lighting
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    
    # Main light (flashlight/player light)
    if flashlightOn:
        light_pos = [playerPosition[0], playerPosition[1] + 30, playerPosition[2], 1.0]
        glLightfv(GL_LIGHT0, GL_POSITION, light_pos)
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.4, 0.4, 0.4, 1.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [1.0, 1.0, 0.9, 1.0])
        glLightfv(GL_LIGHT0, GL_SPECULAR, [0.8, 0.8, 0.7, 1.0])
    else:
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.1, 0.1, 0.1, 1.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.2, 0.2, 0.2, 1.0])
    
    # Torch lighting effects
    if len(torches) > 0:
        nearest_torch = min(torches, key=lambda t: 
            math.sqrt((playerPosition[0] - t[0])**2 + (playerPosition[2] - t[2])**2))
        torch_light_pos = [nearest_torch[0], nearest_torch[1], nearest_torch[2], 1.0]
        flicker_intensity = 0.3 + torchFlicker * 0.4
        glLightfv(GL_LIGHT1, GL_POSITION, torch_light_pos)
        glLightfv(GL_LIGHT1, GL_AMBIENT, [0.1, 0.05, 0.0, 1.0])
        glLightfv(GL_LIGHT1, GL_DIFFUSE, [flicker_intensity, flicker_intensity * 0.7, 0.0, 1.0])
    
    # Draw all game objects
    drawFloor()
    drawMaze()
    drawPlayer()
    drawKey()
    drawCoins()
    drawHealthPotions()
    drawTorches()
    drawTreasures()
    drawEnemies()
    drawShields()
    drawExit()
    
    glDisable(GL_LIGHTING)
    glDisable(GL_BLEND)
    
    # Enhanced UI
    elapsed_time = int(time.time() - gameStartTime)
    
    # Health bar
    health_color = [1, 0, 0] if playerHealth < 30 else [1, 1, 0] if playerHealth < 60 else [0, 1, 0]
    glColor3f(health_color[0], health_color[1], health_color[2])
    draw_text(20, 780, f"Health: {playerHealth}/100")
    
    # Game stats
    glColor3f(1, 1, 1)
    draw_text(20, 750, f"Time: {elapsed_time}s")
    draw_text(20, 720, f"Score: {gameScore}")
    draw_text(20, 690, f"Gold: {coinsCollected}/{totalCoins}")
    draw_text(20, 660, f"Level: {gameLevel}")
    
    # Status indicators
    if hasKey:
        glColor3f(0, 1, 0)
        draw_text(20, 630, "Key: ACQUIRED!")
    else:
        glColor3f(1, 0.5, 0)
        draw_text(20, 630, "Key: Find the ancient key!")
    
    if hasShield:
        glColor3f(0, 0.8, 1)
        draw_text(20, 600, "Shield: ACTIVE")
    
    if not flashlightOn:
        glColor3f(0.8, 0.8, 0)
        draw_text(20, 570, "Flashlight: OFF")
    
    # Game over screens
    if gameWon:
        glColor3f(0, 1, 0)
        draw_text(350, 450, "CONGRATULATIONS!")
        draw_text(380, 420, "YOU ESCAPED!")
        glColor3f(1, 1, 1)
        draw_text(350, 390, f"Final Score: {gameScore}")
        draw_text(300, 360, f"Time: {elapsed_time}s | Health: {playerHealth}")
        draw_text(320, 330, "Press 'R' to play again")
    elif playerHealth <= 0:
        glColor3f(1, 0, 0)
        draw_text(380, 450, "GAME OVER")
        draw_text(360, 420, "You have fallen!")
        glColor3f(1, 1, 1)
        draw_text(350, 390, f"Score: {gameScore}")
        draw_text(320, 360, "Press 'R' to try again")
    elif elapsed_time > 600:  # 10 minute time limit
        gameOver = True
        glColor3f(1, 0.5, 0)
        draw_text(380, 450, "TIME'S UP!")
        draw_text(300, 420, "The dungeon has claimed you!")
        glColor3f(1, 1, 1)
        draw_text(350, 390, f"Score: {gameScore}")
        draw_text(320, 360, "Press 'R' to escape again")
    
    # Enhanced instructions
    glColor3f(0.8, 0.8, 0.8)
    draw_text(20, 80, "WASD: Move | Arrows: Turn | F: Flashlight")
    draw_text(20, 60, "Collect: Gold coins, Health potions, Treasures, Shield")
    draw_text(20, 40, "Avoid: Red enemies (use shield to defeat them)")
    draw_text(20, 20, "Goal: Find the ancient key and escape through the portal!")
    
    # Atmospheric effects
    if not flashlightOn or playerHealth < 30:
        glColor4f(0, 0, 0, 0.3)
        glBegin(GL_QUADS)
        glVertex2f(0, 0)
        glVertex2f(1000, 0)
        glVertex2f(1000, 800)
        glVertex2f(0, 800)
        glEnd()
    
    glutSwapBuffers()

def idle():
    global animationTime
    animationTime += 0.016  # 60 FPS animation
    glutPostRedisplay()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"Enhanced 3D Dungeon Escape - Adventure Awaits!")
    
    # Initialize game
    initializeGame()
    
    glutDisplayFunc(display)
    glutIdleFunc(idle)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    
    print("=== ENHANCED DUNGEON ESCAPE ===")
    print("Welcome, brave adventurer!")
    print("Your mission: Find the ancient key and escape through the magical portal!")
    print("Collect treasures, avoid enemies, and survive the dungeon!")
    print("Good luck!")
    
    glutMainLoop()

if __name__ == "__main__":
    main()