
"""Assignment 1: Make a Car Drive Itself - starter code.

Run it with: python main.py
Keys: Left/Right arrows = steer
A = autopilot on/off
R = reset
Esc = quit
"""
import math
import pygame


# ---------------- Settings ----------------

WIDTH, HEIGHT = 900, 600

BG_COLOR = (235, 235, 225)
LINE_COLOR = (40, 40, 40)
CAR_COLOR = (220, 60, 50)
SENSOR_COLOR = (0, 120, 255)

FPS = 60
TURN_RATE = 4.0
START = (450, 115, 0)

SENSOR_DISTANCE = 25
SENSOR_ANGLES = [-40, -20, 0, 20, 40]
KP = 0.03


class Car:

    def __init__(self, x, y, heading):
        self.x = x
        self.y = y
        self.heading = heading
        self.speed = 2.0

    def move(self, steer):
        """steer: -1.0 = full left, 0.0 = straight,
        +1.0 = full right."""
        # TODO Step 7
        steer = max(-1.0, min(1.0, steer))

        self.heading += steer * TURN_RATE

        rad = math.radians(self.heading)

        self.x += math.cos(rad) * self.speed
        self.y += math.sin(rad) * self.speed
        

    def draw(self, screen):
        rad = math.radians(self.heading)

        nose = (
            self.x + math.cos(rad) * 14,
            self.y + math.sin(rad) * 14
        )

        left = (
            self.x + math.cos(rad + 2.5) * 10,
            self.y + math.sin(rad + 2.5) * 10
        )

        right = (
            self.x + math.cos(rad - 2.5) * 10,
            self.y + math.sin(rad - 2.5) * 10
        )

        pygame.draw.polygon(
            screen, CAR_COLOR, [nose, left, right]
        )


def make_track():
    """Draw the track once on its own surface,
    so sensors can read it."""

    track = pygame.Surface((WIDTH, HEIGHT))
    track.fill(BG_COLOR)

    pygame.draw.ellipse(
        track, LINE_COLOR, (100, 100, 700, 400), 30
    )

    return track


# ---------------- SENSE ----------------

def sensor_points(car):

    """Return a list of (x, y) points just ahead of the car."""
    points = []

    for angle in SENSOR_ANGLES:
        rad = math.radians(car.heading + angle)

        sx = car.x + math.cos(rad) * SENSOR_DISTANCE
        sy = car.y + math.sin(rad) * SENSOR_DISTANCE

        points.append((sx, sy))

    return points
    # TODO Step 8
    


def read_sensors(car, track):
    """Return one True/False per sensor point."""
    readings = []

    for x, y in sensor_points(car):
        readings.append(on_line(track, x, y))

    return readings
    # TODO Step 8
    


# ---------------- THINK ----------------

last_steer = 0.0
def brain(readings):
    """Turn sensor readings into a steering value
    from -1.0 to +1.0."""
    global last_steer

    seen = [angle for angle, on in zip(SENSOR_ANGLES, readings) if on]

    if not seen:
        return last_steer

    error = sum(seen) / len(seen)

    last_steer = KP * error

    return last_steer
  


# ---------------- Manual driving ----------------

def keyboard_steer():
    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT]:
        return -1.0

    if keys[pygame.K_RIGHT]:
        return 1.0

    return 0.0


def on_line(track, x, y):
    """True if the point is inside the window
    and on the dark line."""

    if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
        return False

    r, g, b, _ = track.get_at((int(x), int(y)))

    return r + g + b < 300


def main():

    global last_steer

    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Self-driving 2D car")

    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 26)

    track = make_track()
    car = Car(*START)

    autopilot = False
    frames_off_line = 0
    wobble = 0.0
    prev_steer = 0.0
    frames = 0
    steer = 0.0
    lost_frames = 0
    safety_stopped = False

    running = True

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:

                if event.key==pygame.K_UP:
                    car.speed+=0.5

                if event.key==pygame.K_DOWN:
                    car.speed=max(0, car.speed-0.5)

                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_a:
                    autopilot = not autopilot

                elif event.key == pygame.K_r:
                    car = Car(*START)
                    frames_off_line = 0
                    wobble = 0.0
                    prev_steer = 0.0
                    frames = 0
                    lost_frames = 0
                    safety_stopped = False
                    last_steer = 0.0

        readings = read_sensors(car, track)  # SENSE
        if autopilot and not safety_stopped:
            if not any(readings):
                lost_frames += 1
            else:
                lost_frames = 0

            if lost_frames >= 30:
                safety_stopped = True

        elif not autopilot:
            lost_frames = 0

        steer = (
            brain(readings)
            if autopilot
            else keyboard_steer()
        ) 
        if safety_stopped:
            car.speed = 0
            steer = 0.0             # THINK

        car.move(steer)                   # ACT

        wobble += abs(steer - prev_steer)
        prev_steer = steer
        frames += 1
        if not on_line(track, car.x, car.y):
            frames_off_line += 1

        screen.blit(track, (0, 0))

        car.draw(screen)

        for sx, sy in sensor_points(car):
            pygame.draw.circle(
                screen,
                SENSOR_COLOR,
                (int(sx), int(sy)),
                4
            )

        mode = "AUTOPILOT" if autopilot else "MANUAL"

        text = (
            f"{mode}   steer {steer:+.2f}   "
            f"frames off line: {frames_off_line}   "
            f"wobble: {wobble / frames if frames > 0 else 0.0:.3f}"
)

        screen.blit(
            font.render(text, True, (20, 20, 20)),
            (12, 12)
        )

        screen.blit(
            font.render(
                "[A] autopilot   [R] reset   [Esc] quit",
                True,
                (90, 90, 90)
            ),
            (12, 36)
        )

   

        if safety_stopped:
            screen.blit(
                font.render(
                    "LINE LOST: STOPPED",
                    True,
                    (220, 0, 0)
                ),
                (12, 60)
            )

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
if __name__ == "__main__":
    main()

