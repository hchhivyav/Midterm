import os
from kivy.uix.screenmanager  import Screen
from kivy.uix.boxlayout      import BoxLayout
from kivy.uix.relativelayout import RelativeLayout
from kivy.uix.scrollview     import ScrollView
from kivy.uix.label          import Label
from kivy.uix.button         import Button
from kivy.uix.image          import Image
from kivy.uix.widget         import Widget
from kivy.uix.popup          import Popup
from kivy.core.window        import Window
from kivy.core.audio         import SoundLoader
from kivy.graphics            import Color, RoundedRectangle
from kivy.clock              import Clock
from kivy.app                import App

from settings import *
from riddles  import RIDDLES
from player   import player
from helpers  import set_bg, set_rounded_bg, round_btn

# img 
BASE = os.path.dirname(os.path.abspath(__file__))
IMG  = os.path.join(BASE, "..", "Image")
SND  = os.path.join(BASE, "Sound")

IMG_LOGO         = os.path.join(IMG, "logo.png")
IMG_SETTINGS     = os.path.join(IMG, "Settings.png")
IMG_LEADERBOARD  = os.path.join(IMG, "bar-chart--Streamline-Emoji.png")
IMG_BACK         = os.path.join(IMG, "chevron_backward.png")
IMG_RESTART      = os.path.join(IMG, "SVGRepo_iconCarrier.png")
IMG_HEART        = os.path.join(IMG, "heart-suit--Streamline-Emoji.png")
IMG_HEART_BROKEN = os.path.join(IMG, "broken-heart--Streamline-Emoji.png")
IMG_WRONG        = os.path.join(IMG, "anxious-face--Streamline-Emoji.png")
IMG_LOSE         = os.path.join(IMG, "loudly-crying-face--Streamline-Emoji.png")
IMG_WIN_1        = os.path.join(IMG, "smiling-face-with-smiling-eyes--Streamline-Emoji.png")
IMG_WIN_2        = os.path.join(IMG, "squinting-face-with-tongue--Streamline-Emoji.png")
IMG_WIN_3        = os.path.join(IMG, "star-struck-2--Streamline-Emoji.png")
IMG_STAR_FILLED  = os.path.join(IMG, "star_filled.png")
IMG_STAR_EMPTY   = os.path.join(IMG, "star_empty.png")


def play_sound(filename):
    sound = SoundLoader.load(os.path.join(SND, filename))
    if sound:
        sound.play()



def icon_button(image_path, icon_size, on_press_fn):
    wrap = RelativeLayout(size_hint=(None, 1), width=icon_size + 16)
    wrap.add_widget(Image(
        source=image_path,
        size_hint=(None, None),
        size=(icon_size, icon_size),
        pos_hint={"center_x": 0.5, "center_y": 0.5}
    ))
    btn = Button(size_hint=(1, 1), background_color=(0, 0, 0, 0), background_normal="")
    btn.bind(on_press=on_press_fn)
    wrap.add_widget(btn)
    return wrap


class StartScreen(Screen):
    def on_enter(self):
        self.rebuild()
    def rebuild(self, *args):
        self.clear_widgets()

        H, W   = Window.height, Window.width
        pad_x  = max(24, int(W * 0.08))
        pad_y  = max(20, int(H * 0.04))
        btn_h  = max(48, int(H * 0.072))

        # bg
        root = BoxLayout(
            orientation='vertical',
            padding=[pad_x, pad_y, pad_x, pad_y],
            spacing=0
        )
        set_bg(root, *BG_YELLOW)

        # Logo image
        root.add_widget(Widget(size_hint_y=0.10))
        root.add_widget(Image(source=IMG_LOGO, size_hint=(1, None), height=int(H * 0.18)))
        root.add_widget(Widget(size_hint_y=0.18))

        # Subtitle text
        subtitle = Label(
            text="Simple riddles.\nEndless fun.",
            font_size=max(16, int(H * 0.028)),
            bold=True,
            halign="center",
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=int(H * 0.10)
        )
        subtitle.bind(size=lambda w, v: setattr(w, 'text_size', (w.width, None)))
        root.add_widget(subtitle)
        root.add_widget(Widget())
        start_btn = round_btn(
            "START",
            max(16, int(H * 0.026)),
            BTN_RED,
            TEXT_WHITE,
            height=btn_h,
            radius=btn_h // 2
        )
        start_btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'level_screen'))
        root.add_widget(start_btn)

        root.add_widget(Widget(size_hint_y=0.05))
        self.add_widget(root)

class LevelScreen(Screen):

    def on_enter(self):
        self.clear_widgets()

        H, W      = Window.height, Window.width
        pad_x     = max(20, int(W * 0.06))
        gap       = max(10, int(H * 0.016))
        row_h     = max(52, int(H * 0.082))
        icon_size = max(28, int(H * 0.045))

        root = BoxLayout(
            orientation="vertical",
            padding=[pad_x, int(H * 0.02), pad_x, int(H * 0.02)],
            spacing=gap
        )
        set_bg(root, *BG_YELLOW)

        # setting , level , leaderboard 
        top = BoxLayout(size_hint_y=None, height=max(44, int(H * 0.07)), spacing=10)

        top.add_widget(icon_button(IMG_SETTINGS, icon_size, lambda x: None)) 
        top.add_widget(Label(
            text="Level",
            font_size=max(22, int(H * 0.038)),
            bold=True,
            color=(*TEXT_RED, 1)
        ))
        top.add_widget(icon_button(IMG_LEADERBOARD, icon_size, self.show_score_popup))
        root.add_widget(top)

        scroll   = ScrollView(size_hint=(1, 1))
        list_box = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=gap,
            padding=[0, gap, 0, gap]
        )
        list_box.bind(minimum_height=list_box.setter("height"))

        for riddle in RIDDLES:
            lvl         = riddle["level"]
            is_unlocked = (lvl == 1) or ((lvl - 1) in player["levels_done"])
            stars_done  = player["stars"].get(lvl, 0)
            row = self._make_level_row(lvl, stars_done, is_unlocked, row_h)
            list_box.add_widget(row)

        scroll.add_widget(list_box)
        root.add_widget(scroll)
        self.add_widget(root)

        Clock.schedule_once(lambda dt: setattr(scroll, "scroll_y", 1), 0.05)

    def _make_level_row(self, lvl, stars_done, is_unlocked, row_h):
 
        H          = Window.height
        font_level = max(15, int(H * 0.024))
        font_star  = max(20, int(H * 0.032))
        bg_color   = BG_WHITE          if is_unlocked else (0.82, 0.82, 0.82)
        txt_color  = TEXT_DARK         if is_unlocked else TEXT_GREY

        container = RelativeLayout(size_hint_y=None, height=row_h)

        row = BoxLayout(
            orientation="horizontal",
            size_hint=(1, None),
            height=row_h,
            pos=(0, 0),
            padding=[20, 0, 20, 0]
        )
        set_rounded_bg(row, *bg_color, radius=row_h // 3)

        # Level
        lbl = Label(
            text=f"Level {lvl}",
            font_size=font_level,
            bold=True,
            color=(*txt_color, 1),
            halign="left",
            size_hint_x=0.55
        )
        lbl.bind(size=lambda w, v: setattr(w, "text_size", (w.width, None)))
        row.add_widget(lbl)

        # Star icons
        stars_box = BoxLayout(orientation="horizontal", size_hint_x=0.45, spacing=4)
        stars_box.add_widget(Widget())
        for i in range(3):
            filled        = i < stars_done
            star_img_path = IMG_STAR_FILLED if filled else IMG_STAR_EMPTY
            if os.path.exists(star_img_path):
                stars_box.add_widget(Image(
                    source=star_img_path,
                    size_hint=(None, None),
                    size=(font_star + 4, font_star + 4),
                    pos_hint={"center_y": 0.5}
                ))
            else:
                stars_box.add_widget(Label(
                    text="★" if filled else "☆",
                    font_size=font_star,
                    bold=True,
                    color=(*STAR_GOLD, 1) if filled else (0.70, 0.70, 0.70, 1),
                    size_hint=(None, 1),
                    width=font_star + 8
                ))
        row.add_widget(stars_box)
        container.add_widget(row)

        if is_unlocked:
            tap = Button(
                size_hint=(1, None),
                height=row_h,
                pos=(0, 0),
                background_color=(0, 0, 0, 0),
                background_normal=""
            )
            tap.level_number = lvl
            tap.bind(on_press=self.go_to_game)
            container.add_widget(tap)

        return container

    def go_to_game(self, btn):
        game_screen = self.manager.get_screen("game_screen")
        game_screen.load_level(btn.level_number)
        self.manager.current = "game_screen"

    def show_score_popup(self, btn):

        H     = Window.height
        fn    = max(13, int(H * 0.022))
        btn_h = max(40, int(H * 0.058))

        total_stars    = sum(player["stars"].values())
        levels_cleared = len(player["levels_done"])

        box = BoxLayout(orientation="vertical", padding=20, spacing=10)
        box.add_widget(Label(text=f"Levels completed: {levels_cleared}", font_size=fn, color=(*TEXT_DARK, 1)))
        box.add_widget(Label(text=f"Total stars: {total_stars}",         font_size=fn, color=(*TEXT_DARK, 1)))

        close_btn = round_btn("Close", fn, BTN_RED, TEXT_WHITE, height=btn_h)
        popup     = Popup(title="Your Score", content=box, size_hint=(0.80, 0.45))
        close_btn.bind(on_press=popup.dismiss)
        box.add_widget(close_btn)
        popup.open()

class GameScreen(Screen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_level = 1
        self.hearts        = MAX_HEARTS
        self.wrong_count   = 0
        self.riddle        = None
        self.showing_wrong = False  

    def load_level(self, level_number):
        self.current_level = level_number
        self.hearts        = MAX_HEARTS
        self.wrong_count   = 0
        self.showing_wrong = False
        self.riddle = next((r for r in RIDDLES if r["level"] == level_number), None)
        self._build_screen()

    def _build_screen(self):
        self.clear_widgets()

        H, W = Window.height, Window.width

        pad_x     = max(16, int(W * 0.05))
        gap       = max(8,  int(H * 0.012))
        icon_size = max(24, int(H * 0.036))
        btn_h     = max(44, int(H * 0.072))
        card_h    = max(180, int(H * 0.32)) if self.showing_wrong else max(100, int(H * 0.18))

        bg_color  = BG_DARK_GOLD if self.showing_wrong else BG_YELLOW
        btn_color = BTN_ANSWER_GREY if self.showing_wrong else BTN_ANSWER

        root = BoxLayout(
            orientation='vertical',
            padding=[pad_x, 0, pad_x, int(H * 0.018)],
            spacing=gap
        )
        set_bg(root, *bg_color)
        top = BoxLayout(size_hint_y=None, height=max(44, int(H * 0.055)))
        top.add_widget(icon_button(
            IMG_BACK, icon_size,
            lambda x: setattr(self.manager, 'current', 'level_screen')
        ))
        top.add_widget(Label(
            text=f"Level {self.current_level}",
            font_size=max(16, int(H * 0.030)),
            bold=True,
            color=(*TEXT_RED, 1)
        ))
        top.add_widget(icon_button(
            IMG_RESTART, icon_size,
            lambda x: self.load_level(self.current_level)
        ))
        root.add_widget(top)


        hearts_box = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=max(36, int(H * 0.06)),
            spacing=8
        )
        hearts_box.add_widget(Widget())
        for i in range(MAX_HEARTS):
            img_src = IMG_HEART if i < self.hearts else IMG_HEART_BROKEN
            hearts_box.add_widget(Image(
                source=img_src,
                size_hint=(None, None),
                size=(max(26, int(H * 0.038)),) * 2,
                pos_hint={"center_y": 0.5}
            ))
        hearts_box.add_widget(Widget())
        root.add_widget(hearts_box)

        if self.current_level <= 9:
            difficulty = "Easy"
        elif self.current_level <= 19:
            difficulty = "Medium"
        else:
            difficulty = "Hard"

        root.add_widget(Label(
            text=difficulty,
            font_size=max(13, int(H * 0.020)),
            bold=True,
            color=(*TEXT_DARK, 1),
            size_hint_y=None,
            height=max(24, int(H * 0.035))
        ))

 
        card = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=card_h,
            padding=[24, 12, 24, 12]
        )
        set_rounded_bg(card, *BG_WHITE, radius=20)

        if self.showing_wrong:
            card.add_widget(Image(source=IMG_WRONG, size_hint=(1, 0.6)))
            card.add_widget(Label(
                text="Oops! Wrong – tap any answer to try again.",
                font_size=max(16, int(H * 0.026)),
                bold=True,
                color=(*TEXT_DARK, 1),
                size_hint_y=0.4,
                halign="center"
            ))
        else:
            question = Label(
                text=self.riddle["question"],
                font_size=max(16, int(H * 0.026)),
                color=(*TEXT_DARK, 1),
                halign="center",
                valign="middle",
                size_hint=(1, 1)
            )
            question.bind(size=lambda w, v: setattr(w, 'text_size', (w.width, w.height)))
            card.add_widget(question)

        root.add_widget(card)
        root.add_widget(Widget(size_hint_y=None, height=gap))


        for choice in self.riddle["choices"]:
            btn = Button(
                text=choice,
                font_size=max(13, int(H * 0.022)),
                bold=True,
                size_hint_y=None,
                height=btn_h,
                background_normal="",
                background_color=(0, 0, 0, 0),
                color=(*TEXT_DARK, 1)
            )
          
            def redraw(w, *a, c=btn_color):
                w.canvas.before.clear()
                with w.canvas.before:
                    Color(*c, 1)
                    RoundedRectangle(pos=w.pos, size=w.size, radius=[min(w.height // 2, 22)])
            btn.bind(pos=redraw, size=redraw)
            btn.choice = choice
            btn.bind(on_press=self._on_answer_pressed)
            root.add_widget(btn)

        root.add_widget(Widget()) 
        self.add_widget(root)


    def _on_answer_pressed(self, btn):
        if self.showing_wrong:
            self.showing_wrong = False
            self._build_screen()
            return

        if btn.choice == self.riddle["answer"]:
            self._handle_correct()
        else:
            self._handle_wrong()

    def _handle_correct(self):
        play_sound("win_sound.mp3")

        # save level that already win
        lvl = self.current_level
        if lvl not in player["levels_done"]:
            player["levels_done"].append(lvl)
        new_stars = 3 if self.wrong_count == 0 else (2 if self.wrong_count == 1 else 1)
        if new_stars > player["stars"].get(lvl, 0):
            player["stars"][lvl] = new_stars

        self._show_win_popup(new_stars)

    def _handle_wrong(self):
        play_sound("incorrect_sound.mp3")
        self.hearts      -= 1
        self.wrong_count += 1

        if self.hearts <= 0:
            self._show_lose_popup()
        else:
            self.showing_wrong = True
            self._build_screen()



    def _lower_music(self):
        app = App.get_running_app()
        if hasattr(app, 'music') and app.music:
            app.music.volume = 0.1

    def _restore_music(self, instance):
        app = App.get_running_app()
        if hasattr(app, 'music') and app.music:
            app.music.volume = 0.5

    def _show_win_popup(self, new_stars):
        H = Window.height
        self._lower_music()

        emoji_img = {3: IMG_WIN_3, 2: IMG_WIN_2}.get(new_stars, IMG_WIN_1)

        box = BoxLayout(orientation='vertical', padding=16, spacing=8)
        set_bg(box, 1, 1, 1)

    
        box.add_widget(Image(source=emoji_img, size_hint=(1, None), height=int(H * 0.11)))


        stars_row = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, spacing=8)
        stars_row.add_widget(Widget())
        for i in range(3):
            stars_row.add_widget(Image(
                source=IMG_STAR_FILLED if i < new_stars else IMG_STAR_EMPTY,
                size_hint=(None, None),
                size=(40, 40)
            ))
        stars_row.add_widget(Widget())
        box.add_widget(stars_row)

        box.add_widget(Label(
            text="Yay... You win!",
            font_size=max(16, int(H * 0.026)),
            bold=True,
            color=(*TEXT_DARK, 1),
            size_hint_y=None,
            height=int(H * 0.05)
        ))

        btn_h    = max(44, int(H * 0.062))
        font_btn = max(14, int(H * 0.022))
        btn_row  = BoxLayout(size_hint_y=None, height=btn_h, spacing=10)

        menu_btn = round_btn("Go to menu", font_btn, BTN_YELLOW, TEXT_DARK,  height=btn_h, radius=12)
        next_btn = round_btn("Next Level", font_btn, BTN_GREEN,  TEXT_WHITE, height=btn_h, radius=12)

        popup = Popup(
            title="", separator_height=0,
            content=box, size_hint=(0.82, 0.52),
            background="", background_color=(1, 1, 1, 1)
        )
        popup.bind(on_dismiss=self._restore_music)

        def go_next(x):
            popup.dismiss()
            nxt = self.current_level + 1
            if any(r["level"] == nxt for r in RIDDLES):
                self.load_level(nxt)
            else:
                self.manager.current = "level_screen"

        menu_btn.bind(on_press=lambda x: (popup.dismiss(), setattr(self.manager, 'current', 'level_screen')))
        next_btn.bind(on_press=go_next)

        btn_row.add_widget(menu_btn)
        btn_row.add_widget(next_btn)
        box.add_widget(btn_row)
        popup.open()

    def _show_lose_popup(self):
        play_sound("lose_sound.mp3")
        self._lower_music()

        H = Window.height
        box = BoxLayout(orientation='vertical', padding=16, spacing=8)

        box.add_widget(Label(
            text="Game Over",
            font_size=max(18, int(H * 0.030)),
            bold=True,
            color=(*TEXT_RED, 1),
            size_hint_y=None,
            height=int(H * 0.055)
        ))
        box.add_widget(Image(source=IMG_LOSE, size_hint=(1, None), height=int(H * 0.11)))
        box.add_widget(Label(
            text="You lost all your hearts!",
            font_size=max(15, int(H * 0.024)),
            bold=True,
            color=(*TEXT_DARK, 1),
            size_hint_y=None,
            height=int(H * 0.05)
        ))

        btn_h    = max(44, int(H * 0.062))
        font_btn = max(14, int(H * 0.022))
        btn_row  = BoxLayout(size_hint_y=None, height=btn_h, spacing=10)

        menu_btn  = round_btn("Go to menu", font_btn, BTN_YELLOW, TEXT_DARK,  height=btn_h, radius=12)
        retry_btn = round_btn("Try again",  font_btn, BTN_RED,    TEXT_WHITE, height=btn_h, radius=12)

        popup = Popup(
            title="", separator_height=0,
            content=box, size_hint=(0.82, 0.52),
            background="", background_color=(1, 1, 1, 1)
        )
        popup.bind(on_dismiss=self._restore_music)

        menu_btn.bind(on_press=lambda x: (popup.dismiss(), setattr(self.manager, 'current', 'level_screen')))
        retry_btn.bind(on_press=lambda x: (popup.dismiss(), self.load_level(self.current_level)))

        btn_row.add_widget(menu_btn)
        btn_row.add_widget(retry_btn)
        box.add_widget(btn_row)
        popup.open()