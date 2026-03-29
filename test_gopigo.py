from easygopigo3 import EasyGoPiGo3
import time
import pygame
import math

# Initialisation du robot et des capteurs
gpg = EasyGoPiGo3()
servo = gpg.init_servo()
distance_sensor = gpg.init_distance_sensor()

# Paramètres de la plateforme Pygame
REAL_WIDTH_M = 5
REAL_HEIGHT_M = 3
SCALE = 100  # 1 mètre = 100 pixels
WIDTH, HEIGHT = int(REAL_WIDTH_M * SCALE), int(REAL_HEIGHT_M * SCALE)

# Dimensions du robot (en pixels)
ROBOT_LENGTH_CM = 25
ROBOT_WIDTH_CM = 15
ROBOT_LENGTH_PX = int(ROBOT_LENGTH_CM * SCALE / 100)
ROBOT_WIDTH_PX = int(ROBOT_WIDTH_CM * SCALE / 100)

# Rayon des roues et empattement (en cm)
WHEEL_RADIUS_CM = 3.3
WHEEL_BASE_CM = 11.7

# Initialisation de Pygame
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cartographie des Obstacles")

# Couleurs
WHITE = (255, 255, 255)
RED = (255, 0, 0)
CYAN = (0, 255, 255)
BLUE = (0, 0, 255)
BLACK = (0, 0, 0)

# Position initiale au centre bas, orientation vers le haut
x = WIDTH // 2
y = HEIGHT - ROBOT_LENGTH_PX // 2
angle_deg = 90  # Orientation vers le haut

# Historique du trajet
trace_positions = [(x, y)]
obstacles_positions = []

# Fonction pour mapper les angles du servo
def map_angle(angle):
    return angle + 90

# Fonction pour déplacer la position virtuelle du robot
def avancer(distance_cm):
    global x, y, angle_deg
    distance_px = distance_cm * SCALE / 100
    dx = math.cos(math.radians(angle_deg)) * distance_px
    dy = -math.sin(math.radians(angle_deg)) * distance_px
    x += dx
    y += dy
    trace_positions.append((int(x), int(y)))

# Vérification capteur de distance
if distance_sensor:
    servo.rotate_servo(90)
    time.sleep(1)
    distance = distance_sensor.read_mm() / 10

    print(f"Servo à 0° - Distance : {distance:.2f} cm")
    if distance < 20:
        print("Obstacle trop proche !")
        gpg.set_led(gpg.LED_EYE_LEFT, 255, 0, 0)
        gpg.set_led(gpg.LED_EYE_RIGHT, 255, 0, 0)
    else:
        print("Pas d'obstacle devant.")
        gpg.set_led(gpg.LED_EYE_LEFT, 0, 255, 0)
        gpg.set_led(gpg.LED_EYE_RIGHT, 0, 255, 0)
        time.sleep(2)
        gpg.set_led(gpg.LED_EYE_LEFT, 0, 0, 0)
        gpg.set_led(gpg.LED_EYE_RIGHT, 0, 0, 0)

    print("Démarrage du robot et balayage en cours...")
    gpg.set_speed(100)
    gpg.forward()

    clock = pygame.time.Clock()
    running = True

    while running:
        screen.fill(WHITE)
        pygame.draw.rect(screen, BLACK, (0, 0, WIDTH, HEIGHT), 3)

        # Afficher la trace du robot
        for pos in trace_positions:
            pygame.draw.circle(screen, BLUE, pos, 2)

        # Afficher les obstacles détectés
        for obs in obstacles_positions:
            pygame.draw.circle(screen, RED, obs, 5)

        # Balayage capteur
        for angle in range(-60, 61, 5):
            servo.rotate_servo(map_angle(angle))
            time.sleep(0.01)
            distance = distance_sensor.read_mm() / 10

            obstacle_x = x + int(distance * math.cos(math.radians(angle)) * SCALE / 100)
            obstacle_y = y - int(distance * math.sin(math.radians(angle)) * SCALE / 100)

            if distance < 20:
                gpg.set_led(gpg.LED_EYE_LEFT, 255, 0, 0)
                gpg.set_led(gpg.LED_EYE_RIGHT, 255, 0, 0)
                gpg.stop()

                if (int(obstacle_x), int(obstacle_y)) not in obstacles_positions:
                    obstacles_positions.append((int(obstacle_x), int(obstacle_y)))

                pygame.draw.circle(screen, RED, (int(obstacle_x), int(obstacle_y)), 5)
                print(f"Obstacle détecté à {distance:.2f} cm → arrêt et rotation.")

                gpg.turn_degrees(30)
                angle_deg -= 30  # mise à jour direction
                time.sleep(1)

                gpg.forward()
                break

        # Affichage du robot comme un rectangle orienté
        robot_surface = pygame.Surface((ROBOT_WIDTH_PX, ROBOT_LENGTH_PX))
        robot_surface.fill(CYAN)
        rotated_robot = pygame.transform.rotate(robot_surface, angle_deg - 90)
        robot_rect = rotated_robot.get_rect(center=(int(x), int(y)))
        screen.blit(rotated_robot, robot_rect)

        pygame.display.flip()
        clock.tick(15)

        avancer(1)  # simuler 1 cm de déplacement réel

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                gpg.stop()

    pygame.quit()

else:
    print("Erreur : Capteur de distance non détecté.")
