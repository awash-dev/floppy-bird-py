# Flappy Bird Clone using Kivy
# -----------------------------
# This game uses Kivy to simulate a Flappy Bird-like game.
# Bird can jump ("flap") when you press SPACE or tap the screen.
# Avoid the green pipes. Score increases when you pass pipes.

from kivy.app import App
from kivy.uix.widget import Widget
from kivy.properties import NumericProperty, ObjectProperty, ListProperty
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.button import Button
from kivy.graphics import Rectangle, Color
import random


# -----------------------------
# Bird class (player)
# -----------------------------
class Bird(Widget):
    velocity_y = NumericProperty(0)  # Bird's vertical speed

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Draw a simple red square for the bird
        with self.canvas:
            Color(1, 0, 0)  # Red color
            self.rect = Rectangle(pos=self.pos, size=self.size)
        # Keep the rectangle in sync with the widget
        self.bind(pos=self.update_rect, size=self.update_rect)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def move(self):
        # Apply gravity
        self.velocity_y -= 0.5
        self.y += self.velocity_y

    def flap(self):
        # Give upward boost when flapping
        self.velocity_y = 10


# -----------------------------
# Pipe class (obstacle)
# -----------------------------
class Pipe(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Draw a green rectangle for the pipe
        with self.canvas:
            Color(0, 1, 0)  # Green color
            self.rect = Rectangle(pos=self.pos, size=self.size)
        # Keep rectangle synced
        self.bind(pos=self.update_rect, size=self.update_rect)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size


# -----------------------------
# Game class (main logic)
# -----------------------------
class Game(Widget):
    bird = ObjectProperty(None)
    pipes = ListProperty([])
    score = NumericProperty(0)
    high_score = NumericProperty(0)
    game_over = NumericProperty(1)  # Start with game over (show start screen)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # Create Bird manually (since we don’t use .kv file)
        self.bird = Bird(size=(40, 40), pos=(100, self.center_y))
        self.add_widget(self.bird)

        # Setup keyboard input
        self._keyboard = Window.request_keyboard(self._keyboard_closed, self, 'text')
        if self._keyboard:
            self._keyboard.bind(on_key_down=self._on_keyboard_down)

        self.restart_button = None
        self.start_game()

    def _keyboard_closed(self):
        if self._keyboard:
            self._keyboard.unbind(on_key_down=self._on_keyboard_down)
            self._keyboard = None

    def _on_keyboard_down(self, keyboard, keycode, text, modifiers):
        # SPACEBAR → flap or restart
        if keycode[1] == 'spacebar':
            if self.game_over:
                self.start_game()
            else:
                self.bird.flap()
        return True

    def on_touch_down(self, touch):
        # On tap, either restart or flap
        if self.game_over:
            self.start_game()
        else:
            self.bird.flap()
        return super().on_touch_down(touch)

    def spawn_pipe(self, dt=None):
        """Create top and bottom pipes with a gap in between."""
        if self.game_over:
            return

        gap_y = random.randint(150, self.height - 150)
        gap_size = 150

        bottom_pipe = Pipe(
            pos=(self.width, 0),
            size=(70, gap_y - gap_size / 2)
        )
        top_pipe = Pipe(
            pos=(self.width, gap_y + gap_size / 2),
            size=(70, self.height - (gap_y + gap_size / 2))
        )

        self.pipes.extend([bottom_pipe, top_pipe])
        self.add_widget(bottom_pipe)
        self.add_widget(top_pipe)

    def update(self, dt):
        """Main game loop → move bird, pipes, check collisions"""
        if self.game_over:
            return

        self.bird.move()

        # Bird hits ground or top
        if self.bird.y < 0 or self.bird.top > self.height:
            self.end_game()

        # Move pipes
        for pipe in self.pipes[:]:
            pipe.x -= 4  # Move left

            # Remove pipes off screen
            if pipe.right < 0:
                self.pipes.remove(pipe)
                self.remove_widget(pipe)

            # Collision check
            if pipe.collide_widget(self.bird):
                self.end_game()

            # Scoring (only once per pipe)
            if pipe.right < self.bird.x and not hasattr(pipe, "scored"):
                self.score += 0.5  # Each gap = 1 point (0.5 per pipe)
                pipe.scored = True

    def end_game(self):
        """Stop the game and show restart button."""
        if not self.game_over:
            self.game_over = 1
            if self.score > self.high_score:
                self.high_score = self.score

            # Add restart button
            self.restart_button = Button(
                text=f"Restart (Score: {int(self.score)})",
                size_hint=(0.5, None),
                height=50,
                pos_hint={'center_x': 0.5, 'center_y': 0.5}
            )
            self.restart_button.bind(on_release=lambda *a: self.start_game())
            self.add_widget(self.restart_button)

            # Stop game loops
            Clock.unschedule(self.update)
            Clock.unschedule(self.spawn_pipe)

    def start_game(self, *args):
        """Reset everything and start game loop."""
        self.game_over = 0
        self.score = 0

        # Reset bird
        self.bird.pos = (100, self.center_y)
        self.bird.velocity_y = 0

        # Clear old pipes
        for pipe in self.pipes[:]:
            self.pipes.remove(pipe)
            self.remove_widget(pipe)

        # Remove restart button
        if self.restart_button:
            self.remove_widget(self.restart_button)
            self.restart_button = None

        # Start game loop
        Clock.schedule_interval(self.update, 1.0 / 60.0)
        Clock.schedule_interval(self.spawn_pipe, 1.5)


# -----------------------------
# App class (entry point)
# -----------------------------
class FlappyBirdApp(App):
    def build(self):
        Window.size = (400, 600)  # Game window size
        return Game()


if __name__ == '__main__':
    FlappyBirdApp().run()
