import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from kivy.app            import App
from kivy.uix.screenmanager import ScreenManager
from kivy.core.window    import Window
from kivy.core.audio import SoundLoader

Window.size = (400, 700)
from screens import StartScreen, LevelScreen, GameScreen

class GuessItApp(App):
    def build(self):
        sound_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Sound", "background_sound.mp3")
        self.music = SoundLoader.load(sound_path)
        if self.music:
            self.music.loop   = True
            self.music.volume = 0.5
            self.music.play()
        
        sm = ScreenManager()
        sm.add_widget(StartScreen(name="start_screen"))
        sm.add_widget(LevelScreen(name="level_screen"))
        sm.add_widget(GameScreen(name="game_screen"))
        sm.current = "start_screen"
        return sm


if __name__ == "__main__":
    GuessItApp().run()
