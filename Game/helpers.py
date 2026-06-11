from kivy.graphics    import Color, Rectangle, RoundedRectangle
from kivy.core.window import Window
from kivy.uix.button  import Button


# Shortcuts for screen size
def sw(): return Window.width
def sh(): return Window.height
def sp(pct): return Window.height * (pct / 100)  


def set_bg(widget, r, g, b):
    with widget.canvas.before:
        Color(r, g, b, 1)
        rect = Rectangle(pos=widget.pos, size=widget.size)
    widget.bind(pos=lambda w, v: setattr(rect, 'pos',  v))
    widget.bind(size=lambda w, v: setattr(rect, 'size', v))


def set_rounded_bg(widget, r, g, b, radius=16):
    def redraw(*args):
        widget.canvas.before.clear()
        with widget.canvas.before:
            Color(r, g, b, 1)
            RoundedRectangle(pos=widget.pos, size=widget.size, radius=[radius])
    widget.bind(pos=redraw, size=redraw)
    redraw()


def _make_btn(text, font_size, bg_color, text_color, height, radius):
    btn = Button(
        text=text, font_size=font_size, bold=True,
        size_hint_y=None, height=height,
        background_normal="", background_color=(0, 0, 0, 0),
        color=(*text_color, 1)
    )
    def redraw(*args):
        btn.canvas.before.clear()
        with btn.canvas.before:
            Color(*bg_color, 1)
            RoundedRectangle(pos=btn.pos, size=btn.size, radius=[radius])
    btn.bind(pos=redraw, size=redraw)
    return btn


def round_btn(text, font_size, bg_color, text_color, height=None, radius=None):
    h = height or int(sh() * 0.072)
    return _make_btn(text, font_size, bg_color, text_color, h, radius or h // 2)


def answer_btn(text, font_size, bg_color, text_color, height=None):
    h = height or int(sh() * 0.075)
    return _make_btn(text, font_size, bg_color, text_color, h, h // 3)