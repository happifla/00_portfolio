from PIL import Image, ImageTk
import tkinter as tk
import random
import pygame
import time
import json
import os

CLICK_EVENT = "<Button-1>"
SOUND_ENABLED = False

RANKING_FILE = "ranking.json"


def load_ranking():
    """ランキングデータをファイルから読み込む"""
    if os.path.exists(RANKING_FILE):
        try:
            with open(RANKING_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

                return data
        except Exception:

            return [99 * 60 + 59.99, 99 * 60 + 59.99, 99 * 60 + 59.99]
    else:

        return [99 * 60 + 59.99, 99 * 60 + 59.99, 99 * 60 + 59.99]


def save_ranking(times):
    """ランキングデータをファイルに保存する"""
    try:
        with open(RANKING_FILE, "w", encoding="utf-8") as f:
            json.dump(times, f, ensure_ascii=False, indent=2)

    except Exception:
        return


RANKING_TIMES = load_ranking()


class TitleScreen:
    def __init__(self, root, start_callback, tile_width=72, tile_height=106, w=16, h=9):
        self.root = root
        self.start_callback = start_callback
        self.tile_width = tile_width
        self.tile_height = tile_height
        self.w = w
        self.h = h

        for wgt in root.winfo_children():
            wgt.destroy()

        self.frame = tk.Frame(
            root, width=self.w * self.tile_width, height=self.h * self.tile_height
        )
        self.frame.pack_propagate(False)
        self.frame.pack()

        try:
            img = Image.open("img/bg_title.png")
            img = img.resize(
                (self.w * self.tile_width, self.h * self.tile_height),
                Image.Resampling.LANCZOS,
            )
            self.bg_image = ImageTk.PhotoImage(img)
        except Exception:
            self.bg_image = None

        self.canvas = tk.Canvas(
            self.frame,
            width=self.w * self.tile_width,
            height=self.h * self.tile_height,
            highlightthickness=0,
        )
        self.canvas.pack()

        if self.bg_image:
            self.canvas.create_image(0, 0, anchor="nw", image=self.bg_image)
        else:
            self.canvas.create_rectangle(
                0,
                0,
                self.w * self.tile_width,
                self.h * self.tile_height,
                fill="#1e1e1e",
                outline="",
            )

        self.canvas.create_text(
            self.w * self.tile_width // 2,
            150,
            text="二角取り",
            font=("Arial", 52, "bold"),
            fill="#ffffff",
        )

        self.draw_start_button()

    def draw_start_button(self):
        cx = self.w * self.tile_width // 2
        cy = self.h * self.tile_height // 2 + 80

        btn_w = 360
        btn_h = 75

        x1 = cx - btn_w // 2
        y1 = cy - btn_h // 2
        x2 = cx + btn_w // 2
        y2 = cy + btn_h // 2

        self.start_btn_rect = self.canvas.create_rectangle(
            x1, y1, x2, y2, fill="#2d7d46", outline="#1e5a33", width=4
        )

        self.start_btn_text = self.canvas.create_text(
            cx, cy, text="▶ ゲームスタート", font=("Arial", 20, "bold"), fill="#ffffff"
        )

        self.canvas.tag_bind(self.start_btn_rect, CLICK_EVENT, self.on_start_click)
        self.canvas.tag_bind(self.start_btn_text, CLICK_EVENT, self.on_start_click)

    def on_start_click(self, event):
        self.start_callback(None)


class Tile:
    def __init__(self, suit, value, red=False):
        self.suit = suit
        self.value = value
        self.red = red

    def same_as(self, other):

        return (
            self.suit == other.suit
            and self.value == other.value
            and self.red == other.red
        )

    def label(self):
        if self.suit == "honor":
            return self.value
        if self.red:
            return f"{self.suit[0]}5r"
        return f"{self.suit[0]}{self.value}"

    def image_key(self):

        honor_map = {"東": "e", "南": "s", "西": "w", "北": "n", "発": "g", "中": "r"}

        if self.suit == "honor":
            return honor_map.get(self.value)

        suit_symbol = {"man": "m", "pin": "p", "sou": "s"}.get(self.suit)

        if suit_symbol:
            if self.red:
                return f"r{self.value}{suit_symbol}"
            return f"{self.value}{suit_symbol}"

        return None


def make_number_tiles(tiles, suit):
    for v in range(1, 10):
        if v == 5:

            for _ in range(4):
                tiles.append(Tile(suit, 5, red=False))

            for _ in range(4):
                tiles.append(Tile(suit, 5, red=True))
        else:
            for _ in range(4):
                tiles.append(Tile(suit, v))


def make_honor_tiles(tiles):
    honors = ["東", "南", "西", "北", "発", "中"]
    for h in honors:
        for _ in range(4):
            tiles.append(Tile("honor", h))


def create_tiles() -> list[Tile]:
    tiles: list[Tile] = []

    for suit in ["man", "pin", "sou"]:
        make_number_tiles(tiles, suit)

    make_honor_tiles(tiles)

    return tiles


class SichuanGame:

    def __init__(self, root):
        self.root = root

        for w in root.winfo_children():
            w.destroy()
        self.tile_width = 72
        self.tile_height = 106
        self.w = 16
        self.h = 9

        self.images = {}
        self.bg_image = None
        self.sounds = {}

        self.load_images()
        self.load_sounds()

        self.main_frame = tk.Frame(root)
        self.main_frame.pack()

        canvas_width = self.w * self.tile_width
        canvas_height = self.h * self.tile_height

        self.canvas = tk.Canvas(
            self.main_frame, width=canvas_width, height=canvas_height, bg="white"
        )
        self.canvas.pack(side=tk.LEFT)

        self.button_panel = tk.Frame(self.main_frame, width=200, bg="#2d5016")
        self.button_panel.pack(side=tk.LEFT, fill=tk.Y, padx=0, pady=0)

        self.status_label = tk.Label(
            self.button_panel,
            text="",
            font=("Arial", 14, "bold"),
            bg="#2d5016",
            fg="#ffcc00",
            wraplength=140,
            padx=10,
            pady=15,
        )
        self.status_label.pack(pady=(0, 20))

        self.start_time = time.time()

        self.time_label = tk.Label(
            self.button_panel,
            text="00:00.00",
            font=("Consolas", 20, "bold"),
            bg="#222222",
            fg="#00ff99",
            width=8,
        )

        self.time_label.pack(pady=(10, 20))

        self.sound_button = tk.Label(
            self.button_panel,
            text="🔇効果音 : OFF",
            font=("Arial", 12, "bold"),
            bg="#4a7c59",
            fg="#ffffff",
            padx=15,
            pady=12,
            bd=3,
            relief="raised",
            anchor="center",
        )
        self.sound_button.pack(pady=15, padx=10, fill=tk.X)

        self.sound_button.bind(CLICK_EVENT, self.toggle_sound)

        self.retry_button = tk.Label(
            self.button_panel,
            text="🔄 リトライ",
            font=("Arial", 12, "bold"),
            bg="#4a7c59",
            fg="#ffffff",
            padx=15,
            pady=12,
            bd=3,
            relief="raised",
            anchor="center",
        )
        self.retry_button.pack(pady=10, padx=10, fill=tk.X)
        self.retry_button.bind(CLICK_EVENT, self.retry_game)

        self.back_button = tk.Label(
            self.button_panel,
            text="⬅ タイトルへ",
            font=("Arial", 12, "bold"),
            bg="#4a7c59",
            fg="#ffffff",
            padx=15,
            pady=12,
            bd=3,
            relief="raised",
            anchor="center",
        )
        self.back_button.pack(pady=10, padx=10, fill=tk.X)

        self.back_button.bind(CLICK_EVENT, self.back_to_title)

        self.ranking_frame = tk.Frame(self.button_panel, bg="#222222")
        self.ranking_frame.pack(pady=(20, 0))

        ranking_title = tk.Label(
            self.ranking_frame,
            text="🏆 ベストタイム",
            font=("Arial", 12, "bold"),
            bg="#222222",
            fg="#ffcc00",
        )
        ranking_title.pack(pady=(0, 10))

        self.ranking_labels = []
        self.ranking_delete_buttons = []

        for i in range(3):
            rank_row = tk.Frame(self.ranking_frame, bg="#222222")
            rank_row.pack(pady=2)

            rank_label = tk.Label(
                rank_row,
                text=self._format_ranking_time(i),
                font=("Consolas", 11),
                bg="#222222",
                fg="#ffffff",
                width=15,
                anchor="w",
            )
            rank_label.pack(side=tk.LEFT, padx=(0, 5))
            self.ranking_labels.append(rank_label)

            delete_btn = tk.Label(
                rank_row,
                text="❌",
                font=("Arial", 10),
                bg="#222222",
                fg="#ff4444",
            )
            delete_btn.pack(side=tk.LEFT)
            delete_btn.bind(CLICK_EVENT, lambda e, rank=i: self.delete_ranking(rank))
            self.ranking_delete_buttons.append(delete_btn)

        self.tiles = create_tiles()
        random.shuffle(self.tiles)

        self.board = [[None for _ in range(self.w)] for _ in range(self.h)]

        idx = 0
        for y in range(self.h):
            for x in range(self.w):
                if idx < len(self.tiles):
                    self.board[y][x] = self.tiles[idx]
                    idx += 1

        self.selected = None
        self.hovered = None
        self.tile_objects = {}

        self.hover_rect = self.canvas.create_rectangle(
            0, 0, 0, 0, outline="#ff69b4", width=3, state="hidden"
        )

        self.select_rect = self.canvas.create_rectangle(
            0, 0, 0, 0, outline="#4aa3ff", width=4, state="hidden"
        )

        self.canvas.bind(CLICK_EVENT, self.on_click)
        self.canvas.bind("<Motion>", self.on_hover)
        self.game_cleared = False
        self.update_timer()

        self.redraw()

    def load_images(self):

        try:
            canvas_width = self.w * self.tile_width
            canvas_height = self.h * self.tile_height

            img = Image.open("img/bg.png")
            img = img.resize((canvas_width, canvas_height), Image.Resampling.LANCZOS)
            self.bg_image = ImageTk.PhotoImage(img)

        except Exception:

            self.bg_image = None

        tile_images = {
            "e": "img/e.png",
            "s": "img/s.png",
            "w": "img/w.png",
            "n": "img/n.png",
            "g": "img/g.png",
            "r": "img/r.png",
            "1m": "img/1m.png",
            "2m": "img/2m.png",
            "3m": "img/3m.png",
            "4m": "img/4m.png",
            "5m": "img/5m.png",
            "6m": "img/6m.png",
            "7m": "img/7m.png",
            "8m": "img/8m.png",
            "9m": "img/9m.png",
            "r5m": "img/r5m.png",
            "1p": "img/1p.png",
            "2p": "img/2p.png",
            "3p": "img/3p.png",
            "4p": "img/4p.png",
            "5p": "img/5p.png",
            "6p": "img/6p.png",
            "7p": "img/7p.png",
            "8p": "img/8p.png",
            "9p": "img/9p.png",
            "r5p": "img/r5p.png",
            "1s": "img/1s.png",
            "2s": "img/2s.png",
            "3s": "img/3s.png",
            "4s": "img/4s.png",
            "5s": "img/5s.png",
            "6s": "img/6s.png",
            "7s": "img/7s.png",
            "8s": "img/8s.png",
            "9s": "img/9s.png",
            "r5s": "img/r5s.png",
        }

        for key, filepath in tile_images.items():
            try:
                img = Image.open(filepath)
                img = img.resize(
                    (self.tile_width, self.tile_height), Image.Resampling.LANCZOS
                )

                img = self._apply_rounded_corners(img)
                self.images[key] = ImageTk.PhotoImage(img)

            except Exception:

                self.images[key] = None

    def _apply_rounded_corners(self, img, radius=15):
        """画像に角丸マスクを適用して透過処理"""
        from PIL import ImageDraw

        img = img.convert("RGBA")

        white_bg = Image.new("RGBA", img.size, (255, 255, 255, 255))

        white_bg = Image.alpha_composite(white_bg, img)

        mask = Image.new("L", img.size, 0)
        draw = ImageDraw.Draw(mask)
        draw.rounded_rectangle([(0, 0), img.size], radius=radius, fill=255)

        white_bg.putalpha(mask)

        return white_bg

    def toggle_sound(self, event=None):
        """効果音のオン/オフを切り替え"""
        global SOUND_ENABLED
        SOUND_ENABLED = not SOUND_ENABLED

        if SOUND_ENABLED:
            self.sound_button.config(
                text="🔊効果音 : ON ", bg="#5a8f6a", fg="#ffffff", relief="sunken"
            )

        else:
            self.sound_button.config(
                text="🔇効果音 : OFF", bg="#4a7c59", fg="#ffffff", relief="ridge"
            )

    def load_sounds(self):
        """効果音の読み込み"""
        try:
            pygame.mixer.init()

            try:
                self.sounds["correct"] = pygame.mixer.Sound("sound/correct.wav")

            except Exception:

                self.sounds["correct"] = None

            try:
                self.sounds["incorrect"] = pygame.mixer.Sound("sound/incorrect.wav")

            except Exception:

                self.sounds["incorrect"] = None

            try:
                self.sounds["select"] = pygame.mixer.Sound("sound/select.wav")

            except Exception:

                self.sounds["select"] = None

            try:
                self.sounds["anselect"] = pygame.mixer.Sound("sound/anselect.wav")

            except Exception:

                self.sounds["anselect"] = None

        except Exception:

            return

    def update_timer(self):

        if not self.time_label.winfo_exists():
            return

        if self.game_cleared:
            return

        elapsed = time.time() - self.start_time

        if elapsed >= 99 * 60 + 59.99:
            elapsed = 99 * 60 + 59.99
        minutes = int(elapsed // 60)
        seconds = elapsed % 60

        self.time_label.config(text=f"{minutes:02d}:{seconds:05.2f}")

        self.root.after(100, self.update_timer)

    def can_connect(self, x1, y1, x2, y2):
        """2回以内の曲がり角で繋がるかチェック"""
        if (x1, y1) == (x2, y2):
            return False

        if self.check_straight_line(x1, y1, x2, y2):
            return True

        if self.check_one_turn(x1, y1, x2, y2):
            return True

        if self.check_two_turns(x1, y1, x2, y2):
            return True

        return False

    def check_straight_line(self, x1, y1, x2, y2):
        """直線で繋がるかチェック"""

        if y1 == y2:
            return self._check_line(
                fixed=y1, start=x1, end=x2, limit=self.w, is_horizontal=True
            )

        if x1 == x2:
            return self._check_line(
                fixed=x1, start=y1, end=y2, limit=self.h, is_horizontal=False
            )

        return False

    def _check_line(self, fixed, start, end, limit, is_horizontal):
        """横 or 縦の直線チェックを共通化"""

        check_limit = self.h if is_horizontal else self.w

        if fixed < 0 or fixed >= check_limit:
            return True

        min_v, max_v = min(start, end), max(start, end)

        for v in range(min_v + 1, max_v):
            if 0 <= v < limit:
                tile = self.board[fixed][v] if is_horizontal else self.board[v][fixed]
                if tile is not None:
                    return False

        return True

    def check_one_turn(self, x1, y1, x2, y2):
        """1回の曲がり角で繋がるかチェック"""

        corner1_empty = (
            self.board[y1][x2] is None or (x2, y1) == (x1, y1) or (x2, y1) == (x2, y2)
        )
        if (
            corner1_empty
            and self.check_straight_line(x1, y1, x2, y1)
            and self.check_straight_line(x2, y1, x2, y2)
        ):
            return True

        corner2_empty = (
            self.board[y2][x1] is None or (x1, y2) == (x1, y1) or (x1, y2) == (x2, y2)
        )
        if (
            corner2_empty
            and self.check_straight_line(x1, y1, x1, y2)
            and self.check_straight_line(x1, y2, x2, y2)
        ):

            return True

        return False

    def check_two_turns(self, x1, y1, x2, y2):
        """2回の曲がり角で繋がるかチェック"""

        if self._check_two_turns_axis(
            axis_range=range(-1, self.w + 1),
            fixed1=y1,
            fixed2=y2,
            var1=x1,
            var2=x2,
            is_horizontal=True,
        ):
            return True

        if self._check_two_turns_axis(
            axis_range=range(-1, self.h + 1),
            fixed1=x1,
            fixed2=x2,
            var1=y1,
            var2=y2,
            is_horizontal=False,
        ):
            return True

        return False

    def _check_two_turns_axis(
        self, axis_range, fixed1, fixed2, var1, var2, is_horizontal
    ):
        """横方向・縦方向の2回曲がりチェックを共通化"""

        limit = self.w if is_horizontal else self.h

        for mid in axis_range:
            if not self._corners_are_ok(
                mid, limit, fixed1, fixed2, var1, var2, is_horizontal
            ):
                continue

            if self._three_lines_ok(mid, fixed1, fixed2, var1, var2, is_horizontal):
                return True

        return False

    def _corners_are_ok(self, mid, limit, fixed1, fixed2, var1, var2, is_horizontal):
        """中間点 mid における2つの角が通れるか判定"""

        if mid < 0 or mid >= limit:
            return True

        tile1 = self.board[fixed1][mid] if is_horizontal else self.board[mid][fixed1]
        tile2 = self.board[fixed2][mid] if is_horizontal else self.board[mid][fixed2]

        corner1_ok = tile1 is None or mid == var1
        corner2_ok = tile2 is None or mid == var2

        return corner1_ok and corner2_ok

    def _three_lines_ok(self, mid, fixed1, fixed2, var1, var2, is_horizontal):
        """3 本の直線がすべて通るか判定"""

        if is_horizontal:
            return (
                self.check_straight_line(var1, fixed1, mid, fixed1)
                and self.check_straight_line(mid, fixed1, mid, fixed2)
                and self.check_straight_line(mid, fixed2, var2, fixed2)
            )

        return (
            self.check_straight_line(fixed1, var1, fixed1, mid)
            and self.check_straight_line(fixed1, mid, fixed2, mid)
            and self.check_straight_line(fixed2, mid, fixed2, var2)
        )

    def on_click(self, event):
        pos = self.get_board_pos(event)
        if pos is None:
            return

        x, y = pos

        if self.selected is None:
            self.select_tile(x, y)
        else:
            self.try_remove(x, y)

    def on_hover(self, event):
        """マウスホバー時の処理 - 枠を動かすだけで再描画ゼロ"""
        pos = self.get_board_pos(event)

        if pos == self.hovered:
            return

        self.hovered = pos

        if pos is None:
            self.canvas.itemconfigure(self.hover_rect, state="hidden")
            return

        x, y = pos
        x1, y1, x2, y2 = self._tile_rect(x, y)

        self.canvas.coords(self.hover_rect, x1, y1, x2, y2)
        self.canvas.itemconfigure(self.hover_rect, state="normal")
        self.canvas.tag_raise(self.hover_rect)

    def get_board_pos(self, event):
        x = event.x // self.tile_width
        y = event.y // self.tile_height

        if not (0 <= x < self.w and 0 <= y < self.h):
            return None

        if self.board[y][x] is None:
            return None

        return x, y

    def select_tile(self, x, y):
        self.selected = (x, y)

        x1, y1, x2, y2 = self._tile_rect(x, y)
        self.canvas.coords(self.select_rect, x1, y1, x2, y2)
        self.canvas.itemconfigure(self.select_rect, state="normal")
        self.canvas.tag_raise(self.select_rect)  # 最前面に

        if SOUND_ENABLED and self.sounds.get("select"):
            self.sounds["select"].play()

    def try_remove(self, x, y):
        x2, y2 = self.selected
        t1 = self.board[y][x]
        t2 = self.board[y2][x2]

        if (x, y) == (x2, y2):
            self.selected = None
            self.canvas.itemconfigure(self.select_rect, state="hidden")
            if SOUND_ENABLED and self.sounds.get("anselect"):
                self.sounds["anselect"].play()
            return

        if SOUND_ENABLED and self.sounds.get("select"):
            self.sounds["select"].stop()

        if t1 and t2 and t1.same_as(t2) and self.can_connect(x2, y2, x, y):
            self.remove_tiles(x, y, x2, y2)
        else:
            self.fail_remove()

        self.selected = None
        self.canvas.itemconfigure(self.select_rect, state="hidden")

    def remove_tiles(self, x, y, x2, y2):
        if (x, y) in self.tile_objects:
            self.canvas.delete(self.tile_objects[(x, y)])
            del self.tile_objects[(x, y)]

        if (x2, y2) in self.tile_objects:
            self.canvas.delete(self.tile_objects[(x2, y2)])
            del self.tile_objects[(x2, y2)]
        self.board[y][x] = None
        self.board[y2][x2] = None

        if self.is_cleared():
            self.game_cleared = True
            elapsed = time.time() - self.start_time
            if elapsed >= 99 * 60 + 59.99:
                elapsed = 99 * 60 + 59.99
            minutes = int(elapsed // 60)
            seconds = elapsed % 60
            self.time_label.config(text=f" {minutes:02d}:{seconds:05.2f}")
            self.status_label.config(text="🎉 消去成功!", fg="#00ff00")
            self.update_ranking(elapsed)
            return
        else:
            if self.check_deadlock():
                self.status_label.config(text="⚠ 手詰まりです", fg="#ff4444")
            else:
                self.status_label.config(text="", fg="#ffcc00")

        if SOUND_ENABLED and self.sounds.get("correct"):
            self.sounds["correct"].play()

    def fail_remove(self):
        if SOUND_ENABLED and self.sounds.get("incorrect"):
            self.sounds["incorrect"].play()

    def is_cleared(self):
        for row in self.board:
            for cell in row:
                if cell is not None:
                    return False
        return True

    def check_deadlock(self):
        """手詰まりかどうかをチェック"""
        tiles_positions = []
        for y in range(self.h):
            for x in range(self.w):
                if self.board[y][x] is not None:
                    tiles_positions.append((x, y))

        if len(tiles_positions) < 2:
            return True

        for i in range(len(tiles_positions)):
            for j in range(i + 1, len(tiles_positions)):
                x1, y1 = tiles_positions[i]
                x2, y2 = tiles_positions[j]
                t1 = self.board[y1][x1]
                t2 = self.board[y2][x2]

                if t1.same_as(t2) and self.can_connect(x1, y1, x2, y2):
                    return False  # 消せるペアが見つかった

        return True

    def redraw(self):
        self.canvas.delete("all")
        self.tile_objects.clear()

        if self.bg_image:
            self.canvas.create_image(0, 0, anchor="nw", image=self.bg_image)
        else:
            self.canvas.create_rectangle(
                0,
                0,
                self.w * self.tile_width,
                self.h * self.tile_height,
                fill="#2d5016",
                outline="",
            )

        for y in range(self.h):
            for x in range(self.w):
                tile = self.board[y][x]
                if tile:
                    self._draw_tile(x, y, tile)

        self.hover_rect = self.canvas.create_rectangle(
            0, 0, 0, 0, outline="#ff69b4", width=3, state="hidden"
        )
        self.select_rect = self.canvas.create_rectangle(
            0, 0, 0, 0, outline="#4aa3ff", width=4, state="hidden"
        )

    def _tile_rect(self, x, y):
        x1 = x * self.tile_width
        y1 = y * self.tile_height
        return x1, y1, x1 + self.tile_width, y1 + self.tile_height

    def _draw_tile_content(self, x1, y1, tile):
        """牌の内容を描画してオブジェクトIDを返す"""
        key = tile.image_key()

        if key and key in self.images and self.images[key] is not None:
            img_id = self.canvas.create_image(
                x1 + self.tile_width // 2,
                y1 + self.tile_height // 2,
                image=self.images[key],
            )
            return img_id

        text_id = self.canvas.create_text(
            x1 + self.tile_width // 2,
            y1 + self.tile_height // 2,
            text=tile.label(),
            font=("Arial", 10),
            fill="#000000",
        )
        return text_id

    def _draw_tile(self, x, y, tile):
        """牌を描画してオブジェクトIDを保存（枠はここでは描画しない）"""
        x1, y1, _, _ = self._tile_rect(x, y)

        img_id = self._draw_tile_content(x1, y1, tile)

        self.tile_objects[(x, y)] = img_id

    def retry_game(self, event=None):
        """ゲームをリトライ（牌を再生成してタイマーリセット）"""
        self.start_time = time.time()
        self.game_cleared = False

        self.tiles = create_tiles()
        random.shuffle(self.tiles)

        self.board = [[None for _ in range(self.w)] for _ in range(self.h)]

        idx = 0
        for y in range(self.h):
            for x in range(self.w):
                if idx < len(self.tiles):
                    self.board[y][x] = self.tiles[idx]
                    idx += 1

        self.selected = None

        self.time_label.config(text="00:00.00")

        self.status_label.config(text="", fg="#ffcc00")

        self.redraw()
        self.update_timer()

    def _format_ranking_time(self, rank):
        """ランキングのタイム表示をフォーマット"""
        global RANKING_TIMES
        elapsed = RANKING_TIMES[rank]

        if elapsed >= 99 * 60 + 59.99:
            return f"{rank + 1}位: 99:59.99"

        minutes = int(elapsed // 60)
        seconds = elapsed % 60
        return f"{rank + 1}位: {minutes:02d}:{seconds:05.2f}"

    def update_ranking_display(self):
        """ランキング表示を更新"""
        for i in range(3):
            self.ranking_labels[i].config(text=self._format_ranking_time(i))

    def update_ranking(self, new_time):
        """新しいタイムをランキングに追加"""
        global RANKING_TIMES

        RANKING_TIMES.append(new_time)
        RANKING_TIMES.sort()

        RANKING_TIMES = RANKING_TIMES[:3]

        save_ranking(RANKING_TIMES)

        self.update_ranking_display()

    def delete_ranking(self, rank):
        """指定順位のランキングを削除"""
        global RANKING_TIMES

        RANKING_TIMES[rank] = 99 * 60 + 59.99

        RANKING_TIMES.sort()

        save_ranking(RANKING_TIMES)

        self.update_ranking_display()

    def back_to_title(self, event=None):
        show_title()


root = tk.Tk()
root.title("二角取り")


def start_game(event=None):
    SichuanGame(root)


def show_title():
    TitleScreen(root, start_game)


show_title()
root.mainloop()
