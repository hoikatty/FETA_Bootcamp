import random
import pygame
import numpy as np
from PIL import Image


def load_gif_frames(filepath, scale = 0.7): # courtesy of gemini
    """extracts every frame of an animated GIF as a transparent
       Pygame surface, resizing as well
    
    Parameters
    -----------------
    filepath: string
        stores the name of the gif files
    scale: float
        how much the gifs should scale/resize by
    
    Returns
    ----------------
    frames: arraylist
        contains all the individual frames of the
        gif as pngs and scaled
    """
    
    pil_gif = Image.open(filepath)
    frames = []
    
    new_width = int(pil_gif.width*scale)
    new_height = int(pil_gif.height*scale)
    
    for frame_index in range(pil_gif.n_frames):
        pil_gif.seek(frame_index)
        rgba_frame = pil_gif.convert("RGBA")
        
        pg_surface = pygame.image.fromstring(
            rgba_frame.tobytes(), rgba_frame.size, "RGBA"
        ).convert_alpha()
        
        if scale != 1.0:
            pg_surface = pygame.transform.smoothscale(pg_surface,
                                                      (new_width, new_height))
        
        frames.append(pg_surface)

    return frames


# Want to make a board that operates on a defined cell system instead of pixels
# taken from pygame snake game: https://www.online-python.com/pygame 
CELL = 50
COLS, ROWS = 24, 15 #  number of cells for each row / col
BOTTOM = 30
WIDTH, HEIGHT = COLS * CELL, ROWS * CELL + BOTTOM

#  Center of the board coordinates so it's easier to call on later 
center_col = (COLS // 2) # column 12
center_row = (ROWS // 2) # row 7


def cell_center(col, row):
    """finds coordinates for the center of a cell"""
    return col * CELL + CELL // 2, row * CELL + CELL // 2

cx, cy = cell_center(center_col, center_row) #  mostly for crosshair coordinates


#  class for the mole objects/events
class Mole():
    """Class that creates mole objects/events,
       storing their direction, location, image, and duration
    """

    def __init__(self, direction, x, y, icon, anim_speed=0.2):
        self.direction = direction
        self.x = x  #  x coordinate/direction; left-right
        self.y = y  #  y coordinate/direction; up-down
        self.locx, self.locy = cell_center(x, y)
        
        self.icon = icon
        self.frame_index = 0.0
        self.anim_speed = anim_speed
        self.rect = self.icon[0].get_rect(center=(self.locx, self.locy))

    def hit(self, dead_frames):
        """swaps moles sprite to hit emote at same location for 100 ms"""
        self.icon = dead_frames
        self.frame_index = 0.0
        self.rect = self.icon[0].get_rect(center=(self.locx, self.locy))
    
    def draw(self, surface):
        self.frame_index = (self.frame_index + self.anim_speed) % len(self.icon)
        current_frame = self.icon[int(self.frame_index)]
        surface.blit(current_frame, self.rect)
    
    
def tint_frames(frames, tint_color=(250, 95, 85)):
    """Returns a copy of gif frames with transclucent color overlay
       (courtesy of Gemini)"""
    tinted = []
    for frame in frames:
        copy = frame.copy()
        overlay = pygame.Surface(copy.get_size(), pygame.SRCALPHA)
        overlay.fill(tint_color)
        copy.blit(overlay, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
        tinted.append(copy)
    return tinted


def sequence(icon_list, num_turns=10):
    """ generates random sequence map for mole locations,
        initializes mole objects with location into list
    
    Parameters:
    -----------
    icon_list: arraylist
        The list of icon images to be assigned to mole objects
    num_turns: int
        The length of the sequence/mole list
        
    Returns:
    --------
    moles: arraylist
        The list of initialized mole objects
    """
    
    moles = []
    seq_map = np.random.randint(1, 5, size=num_turns)  # makes array list of 5 turns,
                                                       # with random ints from 1-4
    
    for turn in seq_map:
        chosen_icon = random.choice(icon_list)
        
        if turn == 1:  
            col = random.randint(1, center_col - 3)
            row = center_row
            direction = "left"

        elif turn == 2: 
            col = center_col
            row = random.randint(1, center_row - 3)
            direction = "up"
        
        elif turn == 3: 
            col = random.randint(center_col + 3, COLS - 3)
            row = center_row
            direction = "right"
        
        else:
            col = center_col
            row = random.randint(center_row + 3, ROWS - 3)
            direction = "down"
        
        moles.append(Mole(direction=direction, x=col, y=row, icon=chosen_icon))
        
    return moles


def draw_text(screen, font, text, y, color=(15, 23, 42, 110)):
    """Settings for drawing text"""
    surf = font.render(text, True, color)
    screen.blit(surf, surf.get_rect(center=(cx, y)))

key_to_dir = {
        pygame.K_LEFT: "left",
        pygame.K_UP: "up",
        pygame.K_RIGHT: "right",
        pygame.K_DOWN: "down",
    }
    

def main():
    # taken from pygame snake game board setup (with a bit more customization)
    # https://www.online-python.com/pygame 
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("time to whack some moles !")
    clock = pygame.time.Clock()
    
    # end of pygame snake demo
    
    icons = [
        "angry.GIF", "candy.GIF", "derp.GIF", "happy.GIF", "mog.GIF",
        "nerd.GIF", "prof.GIF", "sad.GIF", "uwu.GIF", "zen.GIF"
    ]
    
    mole_icons = [load_gif_frames(frames) for frames in icons]
    hit_icon = tint_frames(load_gif_frames('dead.GIF'))
    
    big_font = pygame.font.Font('Oliver-Regular.ttf', 56)
    font = pygame.font.SysFont('consolas', 28)

    WHITE = (255, 255, 255)
    LIGHT_GRAY = (173, 173, 173)
    BLACK = (15, 23, 42)

    
    # game stats
    phase = "title"
    moles, turn, avg_rt = [], 0, []
    appeared, spawn_time, next_appear = False, 0, 0
    hit_until = 0
    
    run = True
    while run:
        now = pygame.time.get_ticks()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                run = False
                
            elif event.type == pygame.KEYDOWN:
                # When space is pressed, we want to start the game, setting the
                # stats and start the timer for the next mole to appear
                if event.key == pygame.K_SPACE and phase != "playing":
                    phase = "playing"
                    moles, turn, avg_rt = sequence(mole_icons), 0, []
                    appeared, hit_until = False, 0
                    next_appear = now + random.randint(200,3000)
                        
                # occurs when the mole has appeared but user hasn't clicked keys
                elif phase == "playing" and appeared and hit_until == 0:
                    # when input arrow matches mole direction we want to trigger
                    # the squashed mole image in the original mole location
                    if key_to_dir.get(event.key) == moles[turn].direction:
                        delay = now - spawn_time
                        avg_rt.append(delay)
                        moles[turn].hit(hit_icon)
                        hit_until = now + 100
                                  
        # occurs when user has clicked correct arrow and triggered hit_icon
        if phase == "playing" and hit_until > 0 and now >= hit_until:
            hit_until = 0 
            appeared = False
            turn += 1
            
            # once iterated through all mole turns, the game is over
            if turn >= len(moles):
                phase = "done"
            else: # if not done iterating, move on to next mole
                next_appear = now + random.randint(200,3000)
                
        # when moles haven't appeared but it reaches time when it should appear,
        # moles will appear and records the spawn time of the mole
        elif phase == "playing" and not appeared and now >= next_appear:
            appeared, spawn_time = True, now
            
        screen.fill(WHITE)
        
        # we want the user to press space before setting board,
        # so we draw a title screen
        if phase == "title":
            draw_text(screen, big_font, "it's time to whack some moles !", cy - 30, BLACK)
            draw_text(screen, font, "Use arrow keys to whack | SPACE to begin | ESC to quit", cy + 20, LIGHT_GRAY)

        elif phase == "playing":
            #  Crosshair setup, courtesy of Gemini
            arm = CELL // 4
            pygame.draw.line(screen, BLACK, (cx - arm - 2, cy), (cx + arm-2, cy), 3)
            pygame.draw.line(screen, BLACK, (cx-2, cy - arm), (cx-2, cy + arm), 3)
                        
            # when it's time for the mole to appear, draw on screen
            if appeared:
                moles[turn].draw(screen)
        
        # once we iterate through all the mole objects, we want to calcuate
        # the averages of all logged reaction times and draw an end screen
        elif phase == "done":
            avg_rt = np.mean(avg_rt)
            draw_text(screen, big_font, f"Avg reaction: {avg_rt:.1f} ms", cy - 40, BLACK)
            draw_text(screen, font, "Press SPACE to play again | ESC to quit",
                      cy + 15, LIGHT_GRAY)
       
        
        pygame.display.flip()
        clock.tick(60)

    pygame.display.quit()
    pygame.quit()
    

if __name__ == "__main__":
    main()
