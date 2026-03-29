from easygopigo3 import EasyGoPiGo3
import time

gpg = EasyGoPiGo3()
servo = gpg.init_servo()
my_distance_sensor = gpg.init_distance_sensor()

# Angle du servo
LEFT_ANGLE = 160
RIGHT_ANGLE = 20
CENTER_ANGLE = 90

def scan_direction():
    """Scanne la gauche et la droite et retourne la meilleure direction."""
    servo.rotate_servo(LEFT_ANGLE)
    time.sleep(0.5)
    left_distance = my_distance_sensor.read_mm()
    
    servo.rotate_servo(RIGHT_ANGLE)
    time.sleep(0.5)
    right_distance = my_distance_sensor.read_mm()
    
    servo.rotate_servo(CENTER_ANGLE)
    
    return left_distance, right_distance

def avoid_obstacle():
    """Évite un obstacle en choisissant le meilleur côté."""
    gpg.stop()
    left_distance, right_distance = scan_direction()
    
    if left_distance > right_distance:
        gpg.turn_degrees(-90)  # Tourne à gauche
    else:
        gpg.turn_degrees(90)   # Tourne à droite
    
    gpg.drive_cm(20)

def main():
    servo.rotate_servo(CENTER_ANGLE)  # Positionne le capteur au centre
    gpg.set_speed(300)
    
    while True:
        distance = my_distance_sensor.read_mm()
        if distance < 150:
            avoid_obstacle()
        else:
            gpg.forward()
        time.sleep(0.1)

main()










from easygopigo3 import EasyGoPiGo3
import time
import pygame

# Initialisation du robot
gpg = EasyGoPiGo3()
# Initialisation du capteur de distance
distance_sensor = gpg.init_distance_sensor()

# Seuil de distance pour éviter les obstacles (en cm)
DISTANCE_THRESHOLD = 20  # Ajustable selon l'environnement

# Initialisation de Pygame pour la cartographie
pygame.init()
WIDTH, HEIGHT = 500, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cartographie des Obstacles")

# Définition des couleurs
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLACK = (0, 0, 0)

# Position initiale du robot sur la carte
x, y = WIDTH // 2, HEIGHT // 2

# Vitesse de déplacement du robot sur la carte
dx, dy = 5, 0  # Déplacement initial vers la droite

# Boucle principale
try:
    running = True
    while running:
        screen.fill(WHITE)  # Effacer l'écran
        
        # Gestion des événements pygame
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        # Mesurer la distance devant le robot
        distance = distance_sensor.read_mm() / 10  # Convertir en cm
        
        if distance > DISTANCE_THRESHOLD:
            # Si pas d'obstacle, avancer
            gpg.forward()
            x += dx
            y += dy
        else:
            # Si obstacle détecté, s'arrêter et marquer l'obstacle
            gpg.stop()
            pygame.draw.circle(screen, RED, (x, y), 5)  # Dessiner un point rouge
            time.sleep(0.5)
            
            # Effectuer une manœuvre d'évitement
            gpg.right()  # Tourne à droite
            time.sleep(0.5)
            gpg.forward()
            time.sleep(0.5)
        
        pygame.display.flip()  # Mettre à jour l'affichage
except KeyboardInterrupt:
    # Arrêter le robot proprement en cas d'interruption
    gpg.stop()
    print("Programme interrompu.")
finally:
    pygame.quit()