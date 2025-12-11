
import osmnx as ox
import pygame
import math
import numpy as np

# --- Configuration ---
OSM_FILE = 'map.osm'
TRAIL_NAME = 'una moss'
ANIMATION_DURATION = 60  # in seconds
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
PLAYER_COLOR = (255, 0, 0)  # Red
TRAIL_COLOR = (255, 255, 255)  # White
BACKGROUND_COLOR = (0, 0, 0)  # Black
PLAYER_SIZE = 10
FPS = 60

# --- Main Application ---

def get_trail_nodes(osm_file, trail_name):
    """Extracts nodes for a named trail from an OSM file."""
    try:
        tags = {"highway": True}
        gdf = ox.features_from_xml(filepath=osm_file, tags=tags)
        
        # Filter for the specific trail by name
        trail = gdf[gdf['name'].str.lower() == trail_name.lower()]
        
        if not trail.empty:
            # Get the geometry of the first match
            geometry = trail.iloc[0].geometry
            if geometry.geom_type == 'LineString':
                return list(geometry.coords)
            elif geometry.geom_type == 'MultiLineString':
                # If it's a MultiLineString, we'll take the first LineString
                return list(geometry.geoms[0].coords)
        return None
    except Exception as e:
        print(f"Error processing OSM file: {e}")
        return None

def main():
    """Main function to run the mini-map animation."""
    # 1. Get trail data
    trail_nodes = get_trail_nodes(OSM_FILE, TRAIL_NAME)
    if not trail_nodes:
        print(f"Trail '{TRAIL_NAME}' not found in {OSM_FILE}.")
        return

    # Convert to a numpy array for easier calculations
    trail_points = np.array(trail_nodes)

    # --- Scale the trail to fit the screen ---
    min_coords = np.min(trail_points, axis=0)
    max_coords = np.max(trail_points, axis=0)
    coord_range = max_coords - min_coords
    
    # Prevent division by zero if the trail is a single point
    if coord_range[0] == 0 or coord_range[1] == 0:
        scale = 1
    else:
        scale_x = (SCREEN_WIDTH * 0.8) / coord_range[0]
        scale_y = (SCREEN_HEIGHT * 0.8) / coord_range[1]
        scale = min(scale_x, scale_y)

    # Center the trail
    trail_points = (trail_points - min_coords) * scale
    # Recenter the trail to the middle of the screen space
    trail_center = (np.max(trail_points, axis=0) - np.min(trail_points, axis=0)) / 2
    trail_points -= trail_center
    

    # 2. Initialize Pygame
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Una Moss Trail")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 36)

    # 3. Animation variables
    total_frames = ANIMATION_DURATION * FPS
    current_frame = 0
    running = True

    # Center the player on the screen
    player_screen_pos = np.array([SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2])

    while running and current_frame < total_frames:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # 4. Calculate current position on the trail
        progress = current_frame / total_frames
        point_index = int(progress * (len(trail_points) - 1))
        
        # Ensure we don't go out of bounds
        if point_index >= len(trail_points) - 1:
            point_index = len(trail_points) - 2

        # Current and next points to determine direction
        p1 = trail_points[point_index]
        p2 = trail_points[point_index + 1]

        # Interpolate for smoother movement between points
        segment_progress = (progress * (len(trail_points) - 1)) - point_index
        current_pos = p1 + (p2 - p1) * segment_progress

        # 5. Calculate rotation
        direction_vector = p2 - p1
        angle = math.atan2(direction_vector[1], direction_vector[0])
        # We want the player to point "up", so we rotate the map accordingly
        rotation_angle_rad = angle + math.pi / 2

        # 6. Drawing
        screen.fill(BACKGROUND_COLOR)

        # --- Draw the trail ---
        # Create a transformation matrix to rotate and translate the trail
        cos_angle = math.cos(rotation_angle_rad)
        sin_angle = math.sin(rotation_angle_rad)
        
        # First, center the trail on the current position
        translated_points = trail_points - current_pos
        
        # Then, rotate the points
        rotated_points = np.dot(translated_points, np.array([[cos_angle, -sin_angle], [sin_angle, cos_angle]]))
        
        # Finally, move the rotated points to the center of the screen
        transformed_points = rotated_points + player_screen_pos

        # Draw the transformed trail
        if len(transformed_points) > 1:
            pygame.draw.lines(screen, TRAIL_COLOR, False, transformed_points, 2)

        # --- Draw the player ---
        # A simple triangle pointing up
        player_points = [
            (player_screen_pos[0], player_screen_pos[1] - PLAYER_SIZE),
            (player_screen_pos[0] - PLAYER_SIZE / 2, player_screen_pos[1] + PLAYER_SIZE / 2),
            (player_screen_pos[0] + PLAYER_SIZE / 2, player_screen_pos[1] + PLAYER_SIZE / 2),
        ]
        pygame.draw.polygon(screen, PLAYER_COLOR, player_points)
        
        # --- Draw Timer ---
        remaining_time = ANIMATION_DURATION - (current_frame / FPS)
        timer_text = font.render(f"Time: {remaining_time:.1f}s", True, (255, 255, 255))
        screen.blit(timer_text, (10, 10))


        pygame.display.flip()

        # 7. Update for next frame
        current_frame += 1
        clock.tick(FPS)

    pygame.quit()

if __name__ == '__main__':
    main()
