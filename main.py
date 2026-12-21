# -*- coding: utf-8 -*-
import json, math, os, random, time
from bisect import bisect_right
from itertools import groupby
from kivy.config import Config
Config.set('graphics', 'maxfps', '30')   # дешевле для батареи и CPU
import kivy
from kivy.app import App
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, Rectangle
from kivy.metrics import dp
from kivy.properties import ColorProperty, NumericProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.screenmanager import NoTransition, Screen, ScreenManager
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget

from kivy.core.clipboard import Clipboard
from kivy.core.text import LabelBase
from kivy.graphics import Point

HERE = os.path.dirname(os.path.abspath(__file__))
def use_font(i):
    f = os.path.join(HERE, 'dots%d.ttf' % i)
    if os.path.exists(f): LabelBase.register('Roboto', f)
use_font(1)

SENT = {'ru': [s.strip() for s in '''Когда взошло солнце, город начал просыпаться.|Я открыл окно, и в комнату ворвался свежий воздух.|Если не торопиться, пальцы сами найдут нужные клавиши.|Мы шли по берегу, слушали волны и молчали.|Бабушка испекла пирог, поэтому весь дом пах яблоками.|Он долго думал, но всё же решил поехать.|Зимой темнеет рано, зато вечера становятся уютнее.|Пока чайник закипал, она успела прочитать письмо.|Собака радостно залаяла, увидев хозяина у калитки.|Учиться никогда не поздно, особенно если тебе интересно.|Утром над рекой стоял густой туман.|Кот спит на тёплом окне и видит сны.|Мы вышли из дома, когда город ещё спал.|Хорошая привычка начинается с малого шага.|Дождь стучал по крыше до самого вечера.|Если спешить, ошибок станет только больше.|Старый маяк светил кораблям каждую ночь.|Она открыла книгу и забыла о времени.|Точность важнее скорости, скорость придёт позже.|Горячий чай согревает в холодный день.|Поезд медленно тронулся и увёз нас к морю.|Каждый день пальцы запоминают клавиши всё лучше.|Ветер принёс запах соли, водорослей и свободы.|Программист долго искал ошибку и нашёл лишнюю запятую.'''.split('|')],
        'en': '''When the sun rose, the town began to wake up.|I opened the window, and fresh air filled the room.|If you take your time, your fingers will find the keys.|He thought for a while, but decided to go.|The morning fog was slowly leaving the river.|A small cat sleeps near the warm window.|Good habits start with one tiny step.|Rain kept tapping on the roof all night.|Accuracy comes first and speed will follow.|The old lighthouse guided ships through the dark.|She opened a book and forgot about the time.|Every day your fingers remember the keys better.|The train left the station and headed to the sea.|A quiet room helps you focus on the work.'''.split('|')}
TEXTS = {'Море': 'Море было тихим и светлым. Волны лениво набегали на берег и уходили назад, оставляя мокрые камни. Вдали медленно шёл корабль, а над ним кружили чайки. Хотелось сидеть так долго и ни о чём не думать.',
         'Космос': 'Ракета поднялась над степью и быстро превратилась в яркую точку. За тонкой стенкой корабля начиналась огромная тишина. Звёзды не мигали, а Земля казалась маленьким голубым шаром, на котором уместилась вся наша жизнь.',
         'Город': 'Вечерний город зажигает окна одно за другим. Трамвай звенит на повороте, из пекарни пахнет свежим хлебом, дети спорят, чья очередь держать мяч. Обычный день подходит к концу и обещает вернуться завтра.',
         'Лес': 'В лесу после дождя всё дышит. Капли срываются с веток, под ногами пружинит мох, где-то рядом стучит дятел. Тропинка петляет между соснами и выводит к маленькому озеру, в котором отражается небо.',
         'English': 'The mountain road was narrow and quiet. Pine trees stood on both sides, and a cold stream ran below. We walked for hours, shared bread and water, and reached the top just before sunset.'}
COLORS = {'white': ((1, 1, 1), (0, 0, 0)), 'red': ((1, .27, .23), (.8, .05, .05)), 'green': ((.3, 1, .45), (0, .45, .15)),
          'amber': ((1, .72, .1), (.6, .35, 0)), 'blue': ((.35, .7, 1), (0, .3, .75))}
def dotline(x1, y1, x2, y2, step=None):
    n = max(1, int(math.hypot(x2 - x1, y2 - y1) / (step or dp(6))))
    return [v for i in range(n + 1) for v in (x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n)]
def dotrect(w):
    return (dotline(w.x, w.y, w.right, w.y) + dotline(w.right, w.y, w.right, w.top) +
            dotline(w.right, w.top, w.x, w.top) + dotline(w.x, w.top, w.x, w.y))
def norm(c): return (c if CFG['caps'] else c.lower()).replace('Ё', 'Е').replace('ё', 'е').replace('—', '-').replace('–', '-').replace('«', '"').replace('»', '"')
def eq(a, b): return norm(a) == norm(b)
def make_text(n=None):
    src, lv = CFG['src'], CFG['level']
    if src == 'own' or src == 'text':
        t = CFG['own'] if src == 'own' else TEXTS.get(CFG['text'], TEXTS['Море'])
        t = ' '.join(t.split()) or 'добавьте свой текст'
    elif src == 'sent':
        p = SENT['ru'] if CFG['lang'] == 'ru' else SENT['en'] if CFG['lang'] == 'en' else SENT['ru'] + SENT['en']
        p = sorted(p, key=len); h = len(p) // 2
        p = p[:h] if lv == 'easy' else p[h:] if lv in ('hard', 'pro') else p
        t = ' '.join(random.choice(p) for _ in range(n or CFG['sents']))
    elif CFG['marks']:
        p = SENT['ru'] if CFG['lang'] == 'ru' else SENT['en'] if CFG['lang'] == 'en' else SENT['ru'] + SENT['en']
        p = sorted(p, key=len); h = len(p) // 2
        p = p[:h] if lv == 'easy' else p[h:] if lv in ('hard', 'pro') else p
        n = n or CFG['words']; out = []; bag = []
        while len(out) < n:
            if not bag: bag = random.sample(p, len(p))
            out += bag.pop().split()
        out = out[:n]; out[-1] = out[-1].rstrip(',.!?;:-') + '.'
        if CFG['nums'] or lv == 'pro':
            for i in range(3, n, 9): out.insert(i, str(random.randint(0, 2999)))
        return ' '.join(out)
    else:
        out = gen(n or CFG['words'])
        for i in range(len(out)):
            if (CFG['nums'] or lv == 'pro') and random.random() < .12: out[i] = str(random.randint(0, 2999))
        return ' '.join(out)
    if not CFG['marks']: t = ' '.join(''.join(c for c in t if c.isalnum() or c in ' -').split())
    return t
def ask(title, value, done, multi=False):
    a = App.get_running_app(); mv = ModalView(size_hint=(.92, .7 if multi else .35), pos_hint={'top': .97}, background='', background_color=a.bg, auto_dismiss=False)
    b = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8)); b.add_widget(TLabel(text=title, size_hint_y=None, height=dp(28)))
    ti = TextInput(text=value, multiline=multi, input_filter=None if multi else 'int', background_color=a.bg, foreground_color=a.fg, cursor_color=a.fg, font_size=dp(16)); b.add_widget(ti)
    def ok(*_): mv.dismiss(); done(ti.text.strip())
    if multi: b.add_widget(Btn('Вставить из буфера', lambda x: setattr(ti, 'text', Clipboard.paste()), size_hint_y=None, height=dp(42)))
    row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8)); row.add_widget(Btn('Отмена', lambda x: mv.dismiss())); row.add_widget(Btn('Готово', ok)); b.add_widget(row)
    frame(b); mv.add_widget(b); mv.open()

RU = ("и в не на он с что по это она этот но они мы как из который за свой его все так от для ты бы до вы да только весь ещё мой уже нет если или когда один быть может тот два время рука дело жизнь день человек слово место работа глаз сказать говорить знать стать видеть хотеть идти думать дом вода земля город мир друг голова сторона вопрос лицо страна случай ночь история дорога сила голос окно стол книга ребенок мать отец семья школа улица машина письмо музыка мысль право ответ часть начало конец утро вечер солнце небо море лес поле река гора камень дерево цветок птица собака кошка хлеб молоко чай сердце душа любовь счастье правда красота свобода имя группа система цель путь результат пример проблема решение форма жить любить делать работать читать писать смотреть слушать понимать помнить искать найти дать взять ждать играть учить начать открыть закрыть новый старый большой маленький хороший первый последний долгий короткий высокий светлый теплый быстро медленно очень всегда иногда сегодня завтра здесь там сейчас потом почти вместе снова далеко близко тихо громко просто можно нужно надо через после перед между около без под над при компьютер телефон клавиатура экран программа скорость печать текст буква клавиша тренировка упражнение точность ритм внимание терпение привычка пальцы осанка тишина порядок смысл ошибка успех шаг выбор победа память разговор встреча погода дождь снег ветер туман весна лето осень зима").split()
EN = ("the be to of and a in that have it for not on with he as you do at this but his by from they we say her she or an will my one all would there their what so up out if about who get which go me when make can like time no just him know take people into year your good some could them see other than then now look only come its over think also back after use two how our work first well way even new want because any these give day most us keyboard speed typing practice finger screen word letter number simple quick brown fox jumps lazy dog river mountain window garden coffee morning evening silver golden bridge forest ocean planet rocket engine pencil paper music dream story train travel bright silent gentle strong steady rhythm focus accuracy improve learn write read answer question moment button system program").split()

G = {'0': '01110 10001 10011 10101 11001 10001 01110', '1': '00100 01100 00100 00100 00100 00100 01110',
     '2': '01110 10001 00001 00010 00100 01000 11111', '3': '11110 00001 00001 01110 00001 00001 11110',
     '4': '00010 00110 01010 10010 11111 00010 00010', '5': '11111 10000 11110 00001 00001 10001 01110',
     '6': '00110 01000 10000 11110 10001 10001 01110', '7': '11111 00001 00010 00100 01000 01000 01000',
     '8': '01110 10001 10001 01110 10001 10001 01110', '9': '01110 10001 10001 01111 00001 00010 01100',
     ':': '00000 00100 00100 00000 00100 00100 00000', '%': '11001 11010 00010 00100 01000 01011 10011',
     '-': '00000 00000 00000 11111 00000 00000 00000'}
G = {k: v.split() for k, v in G.items()}
SPR = {'spring': (.7, 170), 'soft': (1, 55), 'snap': (.45, 900), 'none': (1, 100000)}
CFG = dict(kb='system', lang='ru', theme='dark', appear='scatter', spring='spring', speed=1, radius=.42,
           cell=1.0, grid=True, dots=30, dh=14, mode='normal', words=25, time=60, src='words', sents=3, level='mid',
           text='Море', own='', marks=True, caps=True, nums=False, strict=False, back=True, fs=20, lines=4, cursor='u',
           color='white', weight=1, bgdots=True, stats=True, spaces=False)
HIST = []
DOTS = []

def _p(): return os.path.join(App.get_running_app().user_data_dir, 'tt.json')
def load():
    try:
        d = json.load(open(_p(), encoding='utf-8')); CFG.update(d.get('c', {})); HIST[:] = d.get('h', [])
    except Exception: pass
def save():
    try: json.dump({'c': CFG, 'h': HIST[:50]}, open(_p(), 'w', encoding='utf-8'))
    except Exception: pass
def gen(n):
    p = RU if CFG['lang'] == 'ru' else EN if CFG['lang'] == 'en' else RU + EN
    lv = CFG['level']
    if lv == 'easy': p = [w for w in p if len(w) <= 4]
    elif lv in ('hard', 'pro'): p = [w for w in p if len(w) >= 6]
    out, l = [], ''
    for _ in range(n):
        w = random.choice(p)
        if w == l: w = random.choice(p)
        out.append(w); l = w
    return out
def fmt(t): t = int(math.ceil(max(0, t))); return '%d:%02d' % (t // 60, t % 60)
def hx(c): return '%02x%02x%02x' % tuple(int(x * 255) for x in c[:3])
def cells(t):
    o = []
    for i, ch in enumerate(t):
        for r, row in enumerate(G.get(ch, ())):
            for c, b in enumerate(row):
                if b == '1': o.append((i * 6 + c, 6 - r))
    return o
def refresh_all():
    for d in DOTS:
        if d.parent: d.lay()

# ---------- базовые виджеты ----------
class TLabel(Label):
    def __init__(s, dim=False, left=False, **kw):
        kw.setdefault('font_size', dp(15))
        super().__init__(**kw)
        s._d = dim; a = App.get_running_app(); a.bind(fg=s._c, dim=s._c); s._c()
        if left:
            s.halign = 'left'; s.bind(size=lambda w, v: setattr(w, 'text_size', (v[0], None)))
    def _c(s, *_): a = App.get_running_app(); s.color = a.dim if s._d else a.fg

class Btn(ButtonBehavior, TLabel):
    sel = False; cb = None
    def __init__(s, text, cb=None, sel=False, **kw):
        super().__init__(text=text, **kw)
        s.cb = cb; s.sel = sel; s.bind(pos=s.d, size=s.d); s.d()
    def _c(s, *_): s.d()
    def on_release(s):
        if s.cb: s.cb(s)
    def d(s, *_):
        a = App.get_running_app(); s.canvas.before.clear(); s.color = a.bg if s.sel else a.fg
        with s.canvas.before:
            Color(*a.fg)
            if s.sel: Rectangle(pos=s.pos, size=s.size)
            else: Point(points=dotrect(s), pointsize=dp(1.1))
        s.font_size = max(dp(8), min(dp(14), (s.width - dp(8)) / (max(1, len(s.text)) * .6)))

def frame(w):  # пунктир 4/3 dp
    def f(*_):
        a = App.get_running_app(); w.canvas.before.clear()
        with w.canvas.before:
            Color(*a.dim); Point(points=dotrect(w), pointsize=dp(1))
    w.bind(pos=f, size=f); App.get_running_app().bind(dim=f); f()

def cap(w, t):
    b = BoxLayout(orientation='vertical'); b.add_widget(w)
    b.add_widget(TLabel(text=t, dim=True, size_hint_y=None, height=dp(16), font_size=dp(11))); return b

class Dot:
    __slots__ = ('x', 'y', 'vx', 'vy', 'a', 'tx', 'ty', 'ta', 'd')
    def __init__(s, x=0, y=0, a=0, tx=0, ty=0, d=0):
        s.x, s.y, s.a, s.tx, s.ty, s.d, s.vx, s.vy, s.ta = x, y, a, tx, ty, d, 0, 0, 1

class DotDisplay(Widget):
    """Точечный дисплей 5x7. Таймер крутится только пока точки движутся."""
    def __init__(s, **kw):
        super().__init__(**kw)
        s.text = ''; s.dots = []; s.pool = []; s.run = None; s.n = 0; s.cell = 1; s.ox = s.oy = 0
        DOTS.append(s); s.bind(pos=s.lay, size=s.lay); App.get_running_app().bind(fg=s.paint, dim=s.lay)
    def clear(s): s.dots = []; s.text = ''
    def lay(s, *_):
        cols = 6 * max(s.n, 1) - 1
        s.cell = max(1, min(s.width / cols, s.height / 7) * CFG['cell'])
        s.ox = s.x + (s.width - cols * s.cell) / 2; s.oy = s.y + (s.height - 7 * s.cell) / 2
        s.canvas.before.clear()
        if CFG['grid'] and s.n:
            with s.canvas.before:
                Color(*App.get_running_app().dim[:3], .22); r = s.cell * .14
                for i in range(s.n):
                    for c in range(5):
                        for g in range(7):
                            Ellipse(pos=(s.ox + ((i * 6 + c) + .5) * s.cell - r, s.oy + (g + .5) * s.cell - r), size=(2 * r, 2 * r), segments=8)
        s.paint()
    def set(s, t):
        if t == s.text and s.dots: return
        ln = s.n; s.text = t; s.n = len(t); new = cells(t)
        if ln != s.n: s.lay()
        m = CFG['speed']; mode = CFG['appear']
        if not s.dots:
            W = 6 * s.n - 1; rnd = random.Random(3 if mode == 'scatter' else 11)
            for gx, gy in new:
                d = Dot(tx=gx, ty=gy)
                if mode == 'instant' or not m: d.x, d.y, d.a = gx, gy, 1
                elif mode == 'scatter': d.x, d.y, d.d = rnd.uniform(-2, W + 2), rnd.uniform(-2, 9), rnd.uniform(0, .25) * m
                else:
                    d.x, d.y = gx, gy + rnd.uniform(-3, 3)
                    d.d = (gx if mode == 'wave' else gx * .7 + (6 - gy)) * .025 * m
                s.dots.append(d)
        else:
            old = [d for d in s.dots if d.ta > 0]; used = set(); nd = []
            for gx, gy in new:
                best = None; bd = 1e9
                for i, d in enumerate(old):
                    if i in used: continue
                    q = (d.tx - gx) ** 2 + (d.ty - gy) ** 2
                    if q < bd: bd, best = q, i
                if best is None:  # недостающая точка выезжает из ближайшей соседней
                    src = min(nd, key=lambda o: (o.tx - gx) ** 2 + (o.ty - gy) ** 2) if nd else None
                    d = Dot(src.x if src else gx, src.y if src else gy, 0, gx, gy)
                else:
                    used.add(best); d = old[best]; d.tx, d.ty, d.ta = gx, gy, 1
                nd.append(d)
            for i, d in enumerate(old):
                if i not in used: d.ta = 0   # лишние гаснут
            s.dots = nd + [d for i, d in enumerate(old) if i not in used]
        if not s.run: s.run = Clock.schedule_interval(s.step, 1 / 30)
    def step(s, dt):
        z, k0 = SPR[CFG['spring']]; m = CFG['speed']; snap = (not m) or CFG['spring'] == 'none'
        k = k0 / (m * m) if m else 1; c = 2 * z * math.sqrt(k); dt = min(dt, 1 / 20); h = dt / 2
        busy = False; keep = []
        for d in s.dots:
            if d.d > 0: d.d -= dt; busy = True; keep.append(d); continue
            if snap: d.x, d.y, d.a = d.tx, d.ty, d.ta
            else:
                for _ in (0, 1):
                    d.vx += (-k * (d.x - d.tx) - c * d.vx) * h; d.x += d.vx * h
                    d.vy += (-k * (d.y - d.ty) - c * d.vy) * h; d.y += d.vy * h
                d.a += (d.ta - d.a) * min(1, dt * 9 / max(m, .3))
            if d.ta == 0 and d.a < .03: continue
            if abs(d.x - d.tx) > .01 or abs(d.y - d.ty) > .01 or abs(d.vx) > .02 or abs(d.vy) > .02 or abs(d.a - d.ta) > .02: busy = True
            else: d.x, d.y, d.a = d.tx, d.ty, d.ta
            keep.append(d)
        s.dots = keep; s.paint()
        if not busy: s.run = None; return False
    def paint(s, *_):
        fg = App.get_running_app().fg; r0 = s.cell * CFG['radius']
        while len(s.pool) < len(s.dots):
            with s.canvas: col = Color(); el = Ellipse(segments=14)
            s.pool.append((col, el))
        for i, (col, el) in enumerate(s.pool):
            if i < len(s.dots):
                d = s.dots[i]; al = min(1, max(0, d.a)); r = r0 * (.35 + .65 * al)
                col.rgba = (fg[0], fg[1], fg[2], al)
                el.pos = (s.ox + (d.x + .5) * s.cell - r, s.oy + (d.y + .5) * s.cell - r); el.size = (2 * r, 2 * r)
            else: el.size = (0, 0)

class Strip(Widget):
    """Полоска из точек: доля заполненных = прогресс."""
    p = NumericProperty(0)
    f = -1
    def __init__(s, **kw):
        super().__init__(**kw); s.bind(pos=s.draw, size=s.draw, p=s.chk); App.get_running_app().bind(fg=s.draw)
    def chk(s, *_):
        if int(round(s.p * CFG['dots'])) != s.f: s.draw()
    def go(s, v):
        Animation.cancel_all(s, 'p'); v = max(0, min(1, v)); m = CFG['speed']
        if m: Animation(p=v, d=.2 * m).start(s)
        else: s.p = v
    def draw(s, *_):
        a = App.get_running_app(); n = CFG['dots']; s.f = int(round(s.p * n)); s.canvas.clear(); g = s.width / n
        r = min(dp(CFG['dh']), g * .8) / 2
        with s.canvas:
            for i in range(n):
                Color(*a.fg[:3], 1 if i < s.f else .25)
                Ellipse(pos=(s.x + g * (i + .5) - r, s.center_y - r), size=(2 * r, 2 * r), segments=12)

# ---------- экран печати ----------
class TypeScr(Screen):
    built = False
    def __init__(s, **kw):
        super().__init__(**kw)
        s.text = s.typed = ''; s.started = s.finished = False; s.ev = None; s.lines = []; s.starts = [0]; s.total = s.good = 0; s.t0 = 0
        Window.bind(on_textinput=s.wt, on_key_down=s.wk)
    def row(s): return BoxLayout(size_hint_y=None, height=dp(36), spacing=dp(5))
    def build(s):
        r = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(6)); s.add_widget(r)
        top, src, lv = s.row(), s.row(), s.row(); s.opts = s.row(); s.groups = []
        for box, key, items in ((top, 'mode', (('Обычная', 'normal'), ('На время', 'control'))),
                                (src, 'src', (('Слова', 'words'), ('Фразы', 'sent'), ('Тексты', 'text'), ('Свой', 'own'))),
                                (lv, 'level', (('Легко', 'easy'), ('Средне', 'mid'), ('Сложно', 'hard'), ('Эксперт', 'pro')))):
            for n, v in items:
                b = Btn(n, s.pick); b.key, b.val = key, v; s.groups.append(b); box.add_widget(b)
        s.big = DotDisplay(); s.dt = DotDisplay(); s.da = DotDisplay(); s.strip = Strip(size_hint_y=None)
        s.stat = BoxLayout(size_hint_y=None, height=dp(72), spacing=dp(8))
        for w, t in ((s.big, 'WPM'), (s.dt, 'время'), (s.da, 'точность')): s.stat.add_widget(cap(w, t))
        s.lab = TLabel(markup=True, halign='left', valign='top', padding=(dp(8), dp(8)))
        s.lab.bind(size=s.onsize); frame(s.lab); s.lab.bind(on_touch_down=lambda w, t: (w.collide_point(*t.pos) and s.focus()))
        s.hint = TLabel(dim=True, size_hint_y=None, height=dp(16), font_size=dp(9))
        s.ti = TextInput(size_hint=(None, None), size=(dp(1), dp(1)), opacity=0, multiline=False, write_tab=False)
        s.ti.keyboard_suggestions = False; s.ti.bind(text=lambda i, v: s.on_ti(v))
        for w in (top, src, lv, s.opts, s.stat, s.strip, s.lab, s.hint, Btn('Заново', lambda b: s.new(), size_hint_y=None, height=dp(40)), s.ti): r.add_widget(w)
        App.get_running_app().bind(fg=lambda *_: s.render())
    def on_pre_enter(s):
        a = App.get_running_app()
        if not s.built: s.build(); s.built = True; a.dirty = True
        s.strip.height = dp(CFG['dh'] + 8); s.strip.draw(); s.mode_ui()
        s.stat.height = dp(72) if CFG['stats'] else 0; s.stat.opacity = 1 if CFG['stats'] else 0
        s.lab.font_size = dp(CFG['fs']); s.hint.text = 'нажми на текст, чтобы печатать'
        if a.dirty: a.dirty = False; Clock.schedule_once(lambda *_: s.new(), .05)
        else: s.wrap(); s.render(); s.focus()
    def on_leave(s): s.ti.focus = False
    def pick(s, b):
        CFG[b.key] = b.val; save(); s.mode_ui(); s.new()
        if b.val == 'own' and not CFG['own']: s.edit_own()
    def mode_ui(s):
        for b in s.groups: b.sel = CFG[b.key] == b.val; b.d()
        s.opts.clear_widgets()
        if CFG['mode'] == 'control':
            for v in (15, 30, 60, 120):
                b = Btn('%dс' % v, s.settime, sel=v == CFG['time']); b.val = v; s.opts.add_widget(b)
            s.opts.add_widget(Btn('своё %dс' % CFG['time'], lambda b: ask('секунд', str(CFG['time']), lambda v: s.setnum('time', v, 36000))))
        elif CFG['src'] in ('words', 'sent'):
            k, name = ('words', 'слов') if CFG['src'] == 'words' else ('sents', 'фраз')
            s.opts.add_widget(Btn('-', lambda b: s.setnum(k, CFG[k] - (5 if k == 'words' else 1), 10000), size_hint_x=.2))
            s.opts.add_widget(Btn('%d %s' % (CFG[k], name), lambda b: ask('сколько ' + name, str(CFG[k]), lambda v: s.setnum(k, v, 10000))))
            s.opts.add_widget(Btn('+', lambda b: s.setnum(k, CFG[k] + (5 if k == 'words' else 1), 10000), size_hint_x=.2))
        elif CFG['src'] == 'text':
            for n in TEXTS:
                b = Btn(n, s.settext, sel=n == CFG['text']); s.opts.add_widget(b)
        else: s.opts.add_widget(Btn('изменить свой текст', lambda b: s.edit_own()))
    def setnum(s, k, v, top):
        try: CFG[k] = max(1, min(top, int(v)))
        except ValueError: return
        save(); s.mode_ui(); s.new()
    def edit_own(s):
        def done(v): CFG['own'] = v[:20000]; save(); s.new()
        ask('свой текст', CFG['own'], done, True)
    def settext(s, b): CFG['text'] = b.text; save(); s.mode_ui(); s.new()
    def settime(s, b): CFG['time'] = b.val; save(); s.mode_ui(); s.new()
    def focus(s):
        if CFG['kb'] == 'system' and not s.finished: Clock.schedule_once(lambda *_: setattr(s.ti, 'focus', True), .1)
        else: s.ti.focus = False
    def new(s):
        if s.ev: s.ev.cancel(); s.ev = None
        s.started = s.finished = False; s.typed = ''; s.total = s.good = 0; ctl = CFG['mode'] == 'control'
        n = {'words': 60, 'sent': 6}.get(CFG['src']) if ctl else None
        s.text = make_text(n); s.wrap(); s.ti.text = ''
        s.big.clear(); s.big.set('0'); s.da.clear(); s.da.set('100%'); s.dt.clear(); s.dt.set(fmt(CFG['time']) if ctl else '0:00')
        s.strip.go(0); s.render(); s.focus()
    def onsize(s, *_): s.lab.text_size = s.lab.size; s.wrap(); s.render()
    def wrap(s):
        cols = max(8, int((max(s.lab.width, dp(200)) - dp(16)) / (s.lab.font_size * .6)) - 1); s.lines = []; st = pos = 0
        for w in s.text.split(' '):
            end = pos + len(w)
            if end - st > cols and pos > st: s.lines.append((st, pos)); st = pos
            pos = end + 1
        s.lines.append((st, len(s.text))); s.starts = [a for a, _ in s.lines]
    def render(s):
        if not s.lines: return
        a = App.get_running_app(); p = len(s.typed); li = max(0, bisect_right(s.starts, p) - 1)
        fg, dm = hx(a.fg), hx(a.dim); bad = 'ff3b30' if CFG['color'] != 'red' else 'ffcc00'; out = []
        first = max(0, li - 1)
        for k in range(first, min(len(s.lines), first + CFG['lines'])):
            st, en = s.lines[k]; seq = []
            for i in range(st, en):
                c = s.text[i]; sp = c == ' '; show = '·' if sp and CFG['spaces'] else c
                if i < p:
                    ok = eq(s.typed[i], c); seq.append((fg if ok else bad, '' if ok else 's', '·' if sp and not ok else show))
                elif i == p: seq.append((fg, CFG['cursor'], '_' if sp else c))
                else: seq.append((dm, '', show))
            ln = ''
            for (col, f), g in groupby(seq, key=lambda t: t[:2]):
                ch = ''.join(t[2] for t in g).replace('&', '&amp;').replace('[', '&bl;').replace(']', '&br;')
                if f == 'box': ch = '[u][s]%s[/s][/u]' % ch
                elif f: ch = '[%s]%s[/%s]' % (f, ch, f)
                ln += '[color=%s]%s[/color]' % (col, ch)
            out.append(ln)
        s.lab.line_height = 1.4; s.lab.text = '\n'.join(out)
    def on_ti(s, v):
        if CFG['kb'] == 'system':
            if v != s.typed: s.apply(v)
            if s.ti.text != s.typed: s.ti.text = s.typed
    def wt(s, w, t):
        if CFG['kb'] == 'physical' and s.manager and s.manager.current == 't': s.apply(s.typed + t)
    def wk(s, w, key, *a):
        if CFG['kb'] == 'physical' and key == 8 and s.manager and s.manager.current == 't': s.apply(s.typed[:-1])
    def apply(s, nv):
        if s.finished or not s.text: return
        nv = nv.replace('\n', '')[:len(s.text)]
        if not CFG['back'] and not nv.startswith(s.typed): return
        if not s.started and nv: s.started = True; s.t0 = time.time(); s.ev = Clock.schedule_interval(s.tick, .5)
        for k in range(len(s.typed), len(nv)):
            s.total += 1
            if eq(nv[k], s.text[k]): s.good += 1
            elif CFG['strict']: nv = nv[:k]; break
        s.typed = nv; s.render()
        if CFG['mode'] == 'normal':
            s.strip.go(len(nv) / len(s.text))
            if len(nv) >= len(s.text): s.finish()
        elif len(s.text) - len(nv) < 150: s.text += ' ' + make_text({'words': 40, 'sent': 4}.get(CFG['src'])); s.wrap()
    def wpm(s, el): return sum(1 for i, c in enumerate(s.typed) if eq(c, s.text[i])) / 5 / (el / 60) if el >= 1 else 0
    def acc(s): return round(s.good * 100 / s.total) if s.total else 100
    def tick(s, dt):
        el = time.time() - s.t0; ctl = CFG['mode'] == 'control'
        if ctl and el >= CFG['time']: return s.finish()
        s.big.set(str(int(s.wpm(el)))); s.dt.set(fmt(CFG['time'] - el if ctl else el)); s.da.set('%d%%' % s.acc())
        if ctl: s.strip.go(el / CFG['time'])
    def finish(s):
        if s.finished: return
        ctl = CFG['mode'] == 'control'; el = time.time() - s.t0; el = min(el, CFG['time']) if ctl else el
        s.finished = True; s.ti.focus = False
        if s.ev: s.ev.cancel(); s.ev = None
        r = dict(d=time.time(), m=CFG['mode'], n=CFG['time'] if ctl else len(s.text.split()), w=round(s.wpm(el)), a=s.acc(),
                 t=round(el), k=len(s.typed.split()), e=s.total - s.good,
                 c=round(s.wpm(el) * 5), rw=round(len(s.typed.split()) * 60 / el) if el >= 1 else 0)
        HIST.insert(0, r); del HIST[50:]; save(); s.result(r)
    def result(s, r):
        a = App.get_running_app(); mv = ModalView(size_hint=(.9, .85), auto_dismiss=False, background='', background_color=a.bg, overlay_color=(0, 0, 0, .8))
        b = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(8)); dd = DotDisplay(size_hint_y=None, height=dp(130)); b.add_widget(dd)
        b.add_widget(TLabel(text='WPM', dim=True, size_hint_y=None, height=dp(24)))
        for t in ('слов в минуту  %d' % r['rw'], 'знаков в минуту  %d' % r['c'], 'точность  %d%%' % r['a'], 'время  ' + fmt(r['t']), 'слов  %d' % r['k'], 'ошибок  %d' % r['e']): b.add_widget(TLabel(text=t))
        b.add_widget(Btn('Ещё раз', lambda x: (mv.dismiss(), s.new()), size_hint_y=None, height=dp(46)))
        b.add_widget(Btn('Итоги', lambda x: (mv.dismiss(), s.new(), a.go('h')), size_hint_y=None, height=dp(46)))
        mv.add_widget(b); mv.open(); Clock.schedule_once(lambda *_: dd.set(str(r['w'])), .1)

# ---------- итоги ----------
class Chart(Widget):
    def __init__(s, **kw): super().__init__(**kw); s.bind(pos=s.draw, size=s.draw)
    def draw(s, *_):
        a = App.get_running_app(); s.canvas.clear(); v = [r['w'] for r in HIST[:20]][::-1]
        if not v: return
        lo, hi = min(v), max(v); hi = hi if hi > lo else lo + 1; pad = dp(14); W = s.width - 2 * pad; H = s.height - 2 * pad; pts = []
        for i, x in enumerate(v): pts += [s.x + pad + W * i / max(1, len(v) - 1), s.y + pad + H * (x - lo) / (hi - lo)]
        with s.canvas:
            Color(*a.dim)
            for y in (s.y + pad, s.y + pad + H): Point(points=dotline(s.x + pad, y, s.right - pad, y), pointsize=dp(1))
            Color(*a.fg)
            for i in range(0, len(pts) - 2, 2): Point(points=dotline(*pts[i:i + 4]), pointsize=dp(1.4))
            for i in range(0, len(pts), 2): Ellipse(pos=(pts[i] - dp(3), pts[i + 1] - dp(3)), size=(dp(6), dp(6)), segments=10)

class Card(ButtonBehavior, BoxLayout):
    def __init__(s, r, **kw):
        super().__init__(orientation='vertical', size_hint_y=None, height=dp(58), padding=dp(10), **kw); s.o = False
        kind = 'Обычная · %d сл.' % r['n'] if r['m'] == 'normal' else 'Контрольное · %d с' % r['n']
        s.add_widget(TLabel(text='%d WPM   %s' % (r['w'], kind), left=True, size_hint_y=None, height=dp(38)))
        s.det = TLabel(text='точность %d%%  ·  время %s\nслов %d  ·  ошибок %d\n%s' % (r['a'], fmt(r['t']), r['k'], r['e'], time.strftime('%d.%m %H:%M', time.localtime(r['d']))), dim=True, left=True)
        frame(s)
    def on_release(s):
        s.o = not s.o; h = dp(58 + (74 if s.o else 0)); m = CFG['speed']
        if s.o: s.add_widget(s.det)
        if not m:
            s.height = h
            if not s.o: s.remove_widget(s.det)
        else:
            an = Animation(height=h, d=.25 * m, t='out_cubic')
            if not s.o: an.bind(on_complete=lambda *_: s.remove_widget(s.det))
            an.start(s)

class HistScr(Screen):
    built = False; sig = None; ev = None
    def on_pre_enter(s):
        if not s.built:
            r = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8)); s.add_widget(r)
            s.info = TLabel(size_hint_y=None, height=dp(24)); s.ch = Chart(size_hint_y=None, height=dp(120))
            sv = ScrollView(bar_width=dp(2)); s.lst = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(8))
            s.lst.bind(minimum_height=s.lst.setter('height')); sv.add_widget(s.lst)
            for w in (s.info, s.ch, sv, Btn('Очистить', s.clr, size_hint_y=None, height=dp(44))): r.add_widget(w)
            s.built = True
        sig = (len(HIST), HIST[0]['d'] if HIST else 0)
        if sig != s.sig:
            s.sig = sig; s.lst.clear_widgets(); s.ch.draw()
            best = max([r['w'] for r in HIST], default=0); l = HIST[:10]
            s.info.text = 'лучшая %d · средняя %d WPM' % (best, sum(r['w'] for r in l) / len(l)) if l else 'пока нет результатов'
            if s.ev: s.ev.cancel()
            s.q = list(HIST); s.fill()
    def fill(s, *_):   # карточки добавляются порциями, чтобы не лагало
        for _ in range(3):
            if s.q: s.lst.add_widget(Card(s.q.pop(0)))
        s.ev = Clock.schedule_once(s.fill, .04) if s.q else None
    def clr(s, b): HIST.clear(); save(); s.sig = None; s.on_pre_enter()

# ---------- настройки ----------
ROWS = [('Клавиатура', 'kb', [('Системная', 'system'), ('Физическая', 'physical')]),
        ('Цвет точек', 'color', [('Белый', 'white'), ('Красный', 'red'), ('Зелёный', 'green'), ('Янтарь', 'amber'), ('Синий', 'blue')]),
        ('Толщина букв (после перезапуска)', 'weight', [('Тонкие', 0), ('Средние', 1), ('Жирные', 2)]),
        ('Размер текста', 'fs', [('14', 14), ('17', 17), ('20', 20), ('25', 25), ('30', 30)]),
        ('Строк на экране', 'lines', [('2', 2), ('3', 3), ('4', 4), ('6', 6)]),
        ('Курсор', 'cursor', [('Черта', 'u'), ('Зачерк', 's'), ('Двойной', 'box')]),
        ('Точки вместо пробелов', 'spaces', [('Вкл', True), ('Выкл', False)]),
        ('Большие буквы', 'caps', [('Учитывать', True), ('Не важно', False)]),
        ('Запятые и точки', 'marks', [('Вкл', True), ('Выкл', False)]),
        ('Числа в словах', 'nums', [('Вкл', True), ('Выкл', False)]),
        ('Строгий режим', 'strict', [('Вкл', True), ('Выкл', False)]),
        ('Разрешить стирать', 'back', [('Да', True), ('Нет', False)]),
        ('Счётчики сверху', 'stats', [('Вкл', True), ('Выкл', False)]),
        ('Точечный фон', 'bgdots', [('Вкл', True), ('Выкл', False)]),
        ('Язык слов', 'lang', [('RU', 'ru'), ('EN', 'en'), ('Оба', 'mix')]),
        ('Тема', 'theme', [('Тёмная', 'dark'), ('Светлая', 'light')]),
        ('Появление часов', 'appear', [('Россыпь', 'scatter'), ('Волна', 'wave'), ('Диагональ', 'diag'), ('Сразу', 'instant')]),
        ('Перетекание цифр', 'spring', [('Пружина', 'spring'), ('Мягко', 'soft'), ('Резко', 'snap'), ('Без', 'none')]),
        ('Скорость анимаций', 'speed', [('0', 0), ('0.6×', .6), ('1×', 1), ('1.6×', 1.6)]),
        ('Радиус точки', 'radius', [('0.30', .30), ('0.42', .42), ('0.50', .50)]),
        ('Размер ячейки', 'cell', [('1.0', 1.0), ('0.82', .82), ('0.66', .66)]),
        ('Фоновая сетка', 'grid', [('Вкл', True), ('Выкл', False)]),
        ('Полоска: точек', 'dots', [('20', 20), ('30', 30), ('45', 45)]),
        ('Полоска: высота', 'dh', [('9', 9), ('14', 14), ('20', 20)])]

class SetScr(Screen):
    built = False
    def on_pre_enter(s):
        if s.built: return
        s.built = True; sv = ScrollView(bar_width=dp(2)); s.box = BoxLayout(orientation='vertical', size_hint_y=None, padding=dp(12), spacing=dp(6))
        s.box.bind(minimum_height=s.box.setter('height')); sv.add_widget(s.box); s.add_widget(sv); s.i = 0; s.add_rows()
    def add_rows(s, *_):
        for _ in range(2):
            if s.i < len(ROWS):
                t, k, items = ROWS[s.i]; s.i += 1
                s.box.add_widget(TLabel(text=t, dim=True, left=True, size_hint_y=None, height=dp(22), font_size=dp(13)))
                row = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(6)); bs = []
                def pick(b, k=k, bs=bs):
                    CFG[k] = b.val; save(); a = App.get_running_app(); a.dirty = a.dirty or k in ('lang', 'kb', 'marks', 'caps', 'nums', 'strict', 'back')
                    for x in bs: x.sel = x.val == b.val; x.d()
                    if k in ('theme', 'color', 'bgdots'): a.theme()
                    refresh_all()
                for lab, v in items:
                    b = Btn(lab, pick, sel=CFG[k] == v); b.val = v; bs.append(b); row.add_widget(b)
                s.box.add_widget(row)
        if s.i < len(ROWS): Clock.schedule_once(s.add_rows, .03)

class TT(App):
    fg = ColorProperty((1, 1, 1, 1)); bg = ColorProperty((0, 0, 0, 1)); dim = ColorProperty((.5, .5, .5, 1)); dirty = True
    def theme(s):
        d = CFG['theme'] == 'dark'; c = COLORS[CFG['color']][0 if d else 1]
        s.fg = c + (1,); s.bg = (0, 0, 0, 1) if d else (1, 1, 1, 1); Window.clearcolor = s.bg; s.backdrop()
    def backdrop(s, *_):
        r = s.root
        if not r: return
        r.canvas.before.clear()
        if CFG['bgdots']:
            step = dp(18); pts = [v for i in range(int(r.width / step) + 1) for j in range(int(r.height / step) + 1) for v in (i * step, j * step)]
            with r.canvas.before:
                Color(*s.fg[:3], .13)
                for i in range(0, len(pts), 30000): Point(points=pts[i:i + 30000], pointsize=dp(.8))
    def build(s):
        load(); use_font(CFG['weight']); s.theme(); Window.softinput_mode = 'resize'
        root = BoxLayout(orientation='vertical'); s.sm = ScreenManager(transition=NoTransition())
        for n, c in (('t', TypeScr), ('h', HistScr), ('s', SetScr)): s.sm.add_widget(c(name=n))
        nav = BoxLayout(size_hint_y=None, height=dp(52), padding=dp(6), spacing=dp(6)); s.nav = []
        for n, v in (('Печать', 't'), ('Итоги', 'h'), ('Настройки', 's')):
            b = Btn(n, lambda b: s.go(b.val)); b.val = v; s.nav.append(b); nav.add_widget(b)
        root.add_widget(s.sm); root.add_widget(nav); root.bind(size=s.backdrop); s.go('t'); return root
    def go(s, n):
        s.sm.current = n
        for b in s.nav: b.sel = b.val == n; b.d()

if __name__ == '__main__': TT().run()
