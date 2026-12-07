import os
import pygame
import simulation.py as game  # Replace 'whack_a_mole' with your actual filename (without .py)


def setup_headless_pygame():
    # sets up tests so a new window doesn't need to be opened    
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    pygame.display.set_mode((1, 1))


def make_dummy_frames(num_frames=3, size=(40, 40)):
    # makes test frames and GIFs to work with
    frames = []
    for _ in range(num_frames):
        surf = pygame.Surface(size, pygame.SRCALPHA)
        surf.fill((100, 150, 200, 255))
        frames.append(surf)
    return frames


def test_cell_center():
    # tests to see if cells are properly created into a grid
    assert game.cell_center(0, 0) == (25, 25)
    assert game.cell_center(12, 7) == (625, 375)


def test_mole_hit_and_animation():
    # Tests to make sure moles are hit correctly and switch icons in right location
    live_frames = make_dummy_frames(num_frames=4, size=(50, 50))
    dead_frames = make_dummy_frames(num_frames=2, size=(30, 30))

    mole = game.Mole(direction="left", x=4, y=7, icon=live_frames, anim_speed=0.5)
    original_center = mole.rect.center

    # Test to make sure location of dead is still same as original
    mole.hit(dead_frames)
    assert mole.icon == dead_frames
    assert mole.frame_index == 0.0
    assert mole.rect.center == original_center
    assert mole.rect.size == (30, 30)


def test_tint_frames():
    # Tests to make sure original image isn't modified 
    original = make_dummy_frames(num_frames=2)
    before_pixel = original[0].get_at((10, 10))

    tinted = game.tint_frames(original, tint_color=(100, 0, 0))
    after_original_pixel = original[0].get_at((10, 10))
    tinted_pixel = tinted[0].get_at((10, 10))

    assert len(tinted) == len(original)
    assert before_pixel == after_original_pixel
    assert tinted_pixel.r > before_pixel.r


if __name__ == "__main__":
    setup_headless_pygame()
    test_cell_center()
    test_mole_hit_and_animation()
    test_tint_frames()
    pygame.quit()
    print("All tests passed!")
