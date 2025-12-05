import pygame
import time
import json
from Classes import *

pygame.init()
FPS = 15
YELLOW_TIME_1 = 1.5 # Green -> Red yellow time
YELLOW_TIME_2 = 1.5 # Red -> Green yellow time
MINIMUM_GREEN = YELLOW_TIME_1 + 5.0
FONT = pygame.font.Font(None, 20)
window = pygame.display.set_mode((512, 512))
pygame.display.set_caption("Traffic Simulation")
clock = pygame.time.Clock()

# Create instances anticlockwise from going up
signal_0 = Signal(231, 305) # Up
signal_0.become_red()
signal_90 = Signal(305, 279) # Left
signal_90.become_green()
signal_180 = Signal(279, 205) # Down
signal_180.become_red()
signal_270 = Signal(205, 231) # Right
signal_270.become_green()
signals = [signal_0, signal_90, signal_180, signal_270]

road_0 = Road((238, 311), 10, 0, signal_0, fps=FPS) # Up
road_90 = Road((311, 260), 10, 90, signal_90, fps=FPS) # Left
road_180 = Road((260, 163), 10, 180, signal_180, road_0, fps=FPS) # Down
road_270 = Road((163, 238), 10, 270, signal_270, road_90, fps=FPS) # Right
road_0.opposite_road = road_180
road_90.opposite_road = road_270
roads = [road_0, road_90, road_180, road_270]
road_0.roads = roads
road_90.roads = roads
road_180.roads = roads
road_270.roads = roads
road_0.text = FONT.render(f"Road 0 - North going: {len(road_0.cars)}", True, (0, 0, 0))
road_90.text = FONT.render(f"Road 90 - West going: {len(road_90.cars)}", True, (0, 0, 0))
road_180.text = FONT.render(f"Road 180 - South going: {len(road_180.cars)}", True, (0, 0, 0))
road_270.text = FONT.render(f"Road 270 - East going: {len(road_270.cars)}", True, (0, 0, 0))

AI = input("Choose AI (accurate - 1/inaccurate - 2): ").strip().lower()
if AI == "2":
    My_Guy = AIInaccurate(signals, roads, min_green_time=MINIMUM_GREEN)
else:
    My_Guy = AIAccurate(signals, roads, min_green_time=MINIMUM_GREEN)

for road in roads:
    road.get_data()

SIM_DURATION = input("Enter simulation duration in seconds (or press Enter for infinite): ").strip()
if SIM_DURATION.isdigit():
    SIM_DURATION = int(SIM_DURATION) * 1000  # Convert to milliseconds
    print(f"Simulation will run for {SIM_DURATION / 1000} seconds.")
else:
    SIM_DURATION = None
    print("Simulation will run for a looong time.")

def draw(screen, roads):
    window.blit(pygame.image.load("imgs/bg.png"), (0, 0))
    for road in roads:
        for car in road.cars:
            car.draw(screen)
    screen.blit(road_0.text, (0, 0))
    screen.blit(road_90.text, (0, 25))
    screen.blit(road_180.text, (0, 50))
    screen.blit(road_270.text, (0, 75))
    for signal in signals:
        signal.draw(screen)


def update(roads):
    FONT = pygame.font.Font(None, 20)
    for road in roads:
        road.spawn_car()
        road.remove()
        for car in road.cars:
                car.check_move_and_turn()

    for road in roads:
        try:
            for car in road.cars:
                if car.should_turn:
                    car.turn()
                if car.should_move:
                    car.move()
                if (car.angle_facing_initial == 0 and car.rect.y < 173) or \
                   (car.angle_facing_initial == 90 and car.rect.x < 173) or \
                   (car.angle_facing_initial == 180 and car.rect.y > 330) or \
                   (car.angle_facing_initial == 270 and car.rect.x > 330):
                    road.cars.remove(car)
        except IndexError:
            pass
    
    road_0.text = FONT.render(f"Road 0 - North going: {len(road_0.cars)}", True, (0, 0, 0))
    road_90.text = FONT.render(f"Road 90 - West going: {len(road_90.cars)}", True, (0, 0, 0))
    road_180.text = FONT.render(f"Road 180 - South going: {len(road_180.cars)}", True, (0, 0, 0))
    road_270.text = FONT.render(f"Road 270 - East going: {len(road_270.cars)}", True, (0, 0, 0))

for road in roads:
    road.init_cars()
switching_signals = False
switching_1 = False

sim_start_time = time.time()

runtime_data = {
    "AI_Type": "Accurate" if isinstance(My_Guy, AIAccurate) else "Inaccurate",
    "Road_Data": {},
    "Simulation_Duration_s": None,
    "Start_Timestamp": sim_start_time
}

for road in roads:
    runtime_data["Road_Data"][road.dir] = {
        "Initial_Cars": road.init_num_cars,
        "Car_Spawn_Rate": road.car_spawn_rate,
        "Turning_Distribution": {
            "Left": road.dirs_to_turn.count('left'),
            "Forward": road.dirs_to_turn.count('forward'),
            "Right": road.dirs_to_turn.count('right')
        }
    }

with open(f"Data Analysis/Runtime Data {My_Guy.i}.json", "w") as f:
    json.dump(runtime_data, f, indent=4)

while True:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            My_Guy.open_data_file()
            break
    
    if SIM_DURATION and (time.time() - sim_start_time) * 1000 >= SIM_DURATION:
        pygame.quit()
        My_Guy.open_data_file()
        break

    if My_Guy.calculate_switch() and not switching_signals:
        for signal in signals:
            if signal.colour == "green":
                signal.become_yellow()
        switching_signals = True
        switching_1 = True
        switch_start_time = pygame.time.get_ticks()  # Start timer

    if switching_signals:
        if switching_1 and pygame.time.get_ticks() - switch_start_time >= YELLOW_TIME_1 * 1000:
            for signal in signals:
                if signal.colour == "yellow":
                    signal.become_red()
                elif signal.colour == "red":
                    signal.become_yellow()
            switching_1 = False
            switching_2 = True
            switch_start_time = pygame.time.get_ticks()
        if not switching_1 and switching_2 and pygame.time.get_ticks() - switch_start_time >= YELLOW_TIME_2 * 1000:
            for signal in signals:
                if signal.colour == "yellow":
                    signal.become_green()
            switching_2 = False
            switching_signals = False

    update(roads)
    draw(window, roads)

    pygame.display.update()









import pygame
import time
import json
from Classes import *

FPS = 15
YELLOW_TIME_1 = 1.5 # Green -> Red yellow time
YELLOW_TIME_2 = 1.5 # Red -> Green yellow time
MINIMUM_GREEN = YELLOW_TIME_1 + 5.0
FONT = pygame.font.Font(None, 20)
window = pygame.display.set_mode((512, 512))
pygame.display.set_caption("Traffic Simulation")
clock = pygame.time.Clock()

# Create instances anticlockwise from going up
signal_0 = Signal(231, 305) # Up
signal_0.become_red()
signal_90 = Signal(305, 279) # Left
signal_90.become_green()
signal_180 = Signal(279, 205) # Down
signal_180.become_red()
signal_270 = Signal(205, 231) # Right
signal_270.become_green()
signals = [signal_0, signal_90, signal_180, signal_270]

road_0 = Road((238, 311), 10, 0, signal_0, fps=FPS) # Up
road_90 = Road((311, 260), 10, 90, signal_90, fps=FPS) # Left
road_180 = Road((260, 163), 10, 180, signal_180, road_0, fps=FPS) # Down
road_270 = Road((163, 238), 10, 270, signal_270, road_90, fps=FPS) # Right
road_0.opposite_road = road_180
road_90.opposite_road = road_270
roads = [road_0, road_90, road_180, road_270]
road_0.roads = roads
road_90.roads = roads
road_180.roads = roads
road_270.roads = roads
road_0.text = FONT.render(f"Road 0 - North going: {len(road_0.cars)}", True, (0, 0, 0))
road_90.text = FONT.render(f"Road 90 - West going: {len(road_90.cars)}", True, (0, 0, 0))
road_180.text = FONT.render(f"Road 180 - South going: {len(road_180.cars)}", True, (0, 0, 0))
road_270.text = FONT.render(f"Road 270 - East going: {len(road_270.cars)}", True, (0, 0, 0))

AI = "2"
if AI == "2":
    My_Guy = AIInaccurate(signals, roads, min_green_time=MINIMUM_GREEN)
else:
    My_Guy = AIAccurate(signals, roads, min_green_time=MINIMUM_GREEN)

SIM_DURATION = input("Enter simulation duration in seconds (or press Enter for infinite): ").strip()
if SIM_DURATION.isdigit():
    SIM_DURATION = int(SIM_DURATION) * 1000  # Convert to milliseconds
    print(f"Simulation will run for {SIM_DURATION / 1000} seconds.")
else:
    SIM_DURATION = None
    print("Simulation will run for a looong time.")

def draw(screen, roads):
    window.blit(pygame.image.load("imgs/bg.png"), (0, 0))
    for road in roads:
        for car in road.cars:
            car.draw(screen)
    screen.blit(road_0.text, (0, 0))
    screen.blit(road_90.text, (0, 25))
    screen.blit(road_180.text, (0, 50))
    screen.blit(road_270.text, (0, 75))
    for signal in signals:
        signal.draw(screen)


def update(roads):
    FONT = pygame.font.Font(None, 20)
    for road in roads:
        road.spawn_car()
        road.remove()
        for car in road.cars:
                car.check_move_and_turn()

    for road in roads:
        try:
            for car in road.cars:
                if car.should_turn:
                    car.turn()
                if car.should_move:
                    car.move()
                if (car.angle_facing_initial == 0 and car.rect.y < 173) or \
                   (car.angle_facing_initial == 90 and car.rect.x < 173) or \
                   (car.angle_facing_initial == 180 and car.rect.y > 330) or \
                   (car.angle_facing_initial == 270 and car.rect.x > 330):
                    road.cars.remove(car)
        except IndexError:
            pass
    
    road_0.text = FONT.render(f"Road 0 - North going: {len(road_0.cars)}", True, (0, 0, 0))
    road_90.text = FONT.render(f"Road 90 - West going: {len(road_90.cars)}", True, (0, 0, 0))
    road_180.text = FONT.render(f"Road 180 - South going: {len(road_180.cars)}", True, (0, 0, 0))
    road_270.text = FONT.render(f"Road 270 - East going: {len(road_270.cars)}", True, (0, 0, 0))

for road in roads:
    road.init_cars()
switching_signals = False
switching_1 = False

sim_start_time = time.time()

runtime_data = {
    "AI_Type": "Accurate" if isinstance(My_Guy, AIAccurate) else "Inaccurate",
    "Road_Data": {},
    "Simulation_Duration_s": None,
    "Start_Timestamp": sim_start_time
}

for road in roads:
    runtime_data["Road_Data"][road.dir] = {
        "Initial_Cars": road.init_num_cars,
        "Car_Spawn_Rate": road.car_spawn_rate,
        "Turning_Distribution": {
            "Left": road.dirs_to_turn.count('left'),
            "Forward": road.dirs_to_turn.count('forward'),
            "Right": road.dirs_to_turn.count('right')
        }
    }

with open(f"Data Analysis/Runtime Data {My_Guy.i}.json", "w") as f:
    json.dump(runtime_data, f, indent=4)

while True:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            My_Guy.open_data_file()
            break
    
    if SIM_DURATION and (time.time() - sim_start_time) * 1000 >= SIM_DURATION:
        pygame.quit()
        My_Guy.open_data_file()
        break

    if My_Guy.calculate_switch() and not switching_signals:
        for signal in signals:
            if signal.colour == "green":
                signal.become_yellow()
        switching_signals = True
        switching_1 = True
        switch_start_time = pygame.time.get_ticks()  # Start timer

    if switching_signals:
        if switching_1 and pygame.time.get_ticks() - switch_start_time >= YELLOW_TIME_1 * 1000:
            for signal in signals:
                if signal.colour == "yellow":
                    signal.become_red()
                elif signal.colour == "red":
                    signal.become_yellow()
            switching_1 = False
            switching_2 = True
            switch_start_time = pygame.time.get_ticks()
        if not switching_1 and switching_2 and pygame.time.get_ticks() - switch_start_time >= YELLOW_TIME_2 * 1000:
            for signal in signals:
                if signal.colour == "yellow":
                    signal.become_green()
            switching_2 = False
            switching_signals = False

    update(roads)
    draw(window, roads)

    pygame.display.update()