"""
Chess Game using graphics.py (John Zelle's graphics library)
Run with: python chess_game.py
Requires: graphics.py in the same folder (download from https://mcsp.wartburg.edu/zelle/python/)
"""

from graphics import *
import time

# ─────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────
SQUARE  = 80          # pixels per square
OFFSET  = 40          # board margin
WIN_W   = SQUARE * 8 + OFFSET * 2
WIN_H   = SQUARE * 8 + OFFSET * 2 + 60  # extra space for status bar

# Colours (used as strings for graphics.py)
LIGHT_SQ    = "#F0D9B5"
DARK_SQ     = "#B58863"
HIGHLIGHT   = "#F6F669"
LEGAL_COLOR = "#44AA4480"
BG_COLOR    = "#1a1a2e"
STATUS_BG   = "#16213e"
TEXT_COLOR  = "#EEEEEE"
CHECK_COLOR = "#CC2222"

# ─────────────────────────────────────────────
#  PIECE UNICODE SYMBOLS  (dictionary)
# ─────────────────────────────────────────────
PIECE_SYMBOLS: dict = {
    "wK": "♔",  "wQ": "♕",  "wR": "♖",
    "wB": "♗",  "wN": "♘",  "wP": "♙",
    "bK": "♚",  "bQ": "♛",  "bR": "♜",
    "bB": "♝",  "bN": "♞",  "bP": "♟",
}

PIECE_COLORS: dict = {
    "w": "white",
    "b": "#111111",
}

# ─────────────────────────────────────────────
#  INITIAL BOARD  (dictionary: (row,col) -> piece or None)
#  row 0 = black's back rank, row 7 = white's back rank
# ─────────────────────────────────────────────
BACK_RANK: list = ["R", "N", "B", "Q", "K", "B", "N", "R"]

def make_initial_board() -> dict:
    board = {}
    for col in range(8):
        board[(0, col)] = f"b{BACK_RANK[col]}"
        board[(1, col)] = "bP"
        board[(7, col)] = f"w{BACK_RANK[col]}"
        board[(6, col)] = "wP"
    for row in range(2, 6):
        for col in range(8):
            board[(row, col)] = None
    return board

# ─────────────────────────────────────────────
#  HELPER FUNCTIONS
# ─────────────────────────────────────────────
def color_of(piece: str) -> str:
    return piece[0] if piece else ""

def opponent(color: str) -> str:
    return "b" if color == "w" else "w"

def square_to_pixel(row: int, col: int) -> tuple:
    """Convert board (row,col) to pixel centre."""
    x = OFFSET + col * SQUARE + SQUARE // 2
    y = OFFSET + row * SQUARE + SQUARE // 2
    return x, y

def pixel_to_square(x: float, y: float) -> tuple:
    """Convert pixel click to board (row,col). Returns (-1,-1) if outside."""
    col = int((x - OFFSET) // SQUARE)
    row = int((y - OFFSET) // SQUARE)
    if 0 <= row < 8 and 0 <= col < 8:
        return row, col
    return -1, -1

# ─────────────────────────────────────────────
#  MOVE GENERATION  (returns list of (row,col) tuples)
# ─────────────────────────────────────────────
def get_legal_moves(board: dict, pos: tuple, turn: str,
                    en_passant: tuple, castling: dict) -> list:
    piece = board.get(pos)
    if not piece or color_of(piece) != turn:
        return []
    moves = _raw_moves(board, pos, en_passant, castling)
    # Filter moves that leave own king in check
    legal = []
    for m in moves:
        test_board = _apply_move(board, pos, m, en_passant, castling)[0]
        if not _king_in_check(test_board, turn):
            legal.append(m)
    return legal

def _raw_moves(board: dict, pos: tuple, en_passant: tuple, castling: dict) -> list:
    row, col = pos
    piece = board[pos]
    ptype = piece[1]
    color = piece[0]
    moves = []

    # ── Pawn ──
    if ptype == "P":
        direction = -1 if color == "w" else 1
        start_row = 6 if color == "w" else 1
        # forward
        nr = row + direction
        if 0 <= nr < 8 and board.get((nr, col)) is None:
            moves.append((nr, col))
            # double push from start
            if row == start_row and board.get((row + 2 * direction, col)) is None:
                moves.append((row + 2 * direction, col))
        # captures
        for dc in [-1, 1]:
            nc = col + dc
            if 0 <= nc < 8 and 0 <= nr < 8:
                target = board.get((nr, nc))
                if target and color_of(target) != color:
                    moves.append((nr, nc))
                # en passant
                if (nr, nc) == en_passant:
                    moves.append((nr, nc))

    # ── Knight ──
    elif ptype == "N":
        for dr, dc in [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]:
            nr, nc = row+dr, col+dc
            if 0 <= nr < 8 and 0 <= nc < 8:
                target = board.get((nr, nc))
                if not target or color_of(target) != color:
                    moves.append((nr, nc))

    # ── Bishop ──
    elif ptype == "B":
        moves += _slide(board, pos, color, [(-1,-1),(-1,1),(1,-1),(1,1)])

    # ── Rook ──
    elif ptype == "R":
        moves += _slide(board, pos, color, [(-1,0),(1,0),(0,-1),(0,1)])

    # ── Queen ──
    elif ptype == "Q":
        moves += _slide(board, pos, color,
                        [(-1,-1),(-1,1),(1,-1),(1,1),(-1,0),(1,0),(0,-1),(0,1)])

    # ── King ──
    elif ptype == "K":
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row+dr, col+dc
                if 0 <= nr < 8 and 0 <= nc < 8:
                    target = board.get((nr, nc))
                    if not target or color_of(target) != color:
                        moves.append((nr, nc))
        # Castling
        cr = castling.get(color, {})
        if cr.get("K") and not _king_in_check(board, color):
            if board.get((row,5)) is None and board.get((row,6)) is None:
                if not _square_attacked(board, (row,5), opponent(color)) \
                   and not _square_attacked(board, (row,6), opponent(color)):
                    moves.append((row, 6))
        if cr.get("Q") and not _king_in_check(board, color):
            if board.get((row,3)) is None and board.get((row,2)) is None \
               and board.get((row,1)) is None:
                if not _square_attacked(board, (row,3), opponent(color)) \
                   and not _square_attacked(board, (row,2), opponent(color)):
                    moves.append((row, 2))

    return moves

def _slide(board: dict, pos: tuple, color: str, directions: list) -> list:
    row, col = pos
    moves = []
    for dr, dc in directions:
        nr, nc = row+dr, col+dc
        while 0 <= nr < 8 and 0 <= nc < 8:
            target = board.get((nr, nc))
            if target:
                if color_of(target) != color:
                    moves.append((nr, nc))
                break
            moves.append((nr, nc))
            nr += dr
            nc += dc
    return moves

def _square_attacked(board: dict, sq: tuple, by_color: str) -> bool:
    for pos, piece in board.items():
        if piece and color_of(piece) == by_color:
            raw = _raw_moves(board, pos, None, {"w":{}, "b":{}})
            if sq in raw:
                return True
    return False

def _king_in_check(board: dict, color: str) -> bool:
    king_pos = None
    for pos, piece in board.items():
        if piece == f"{color}K":
            king_pos = pos
            break
    if king_pos is None:
        return False
    return _square_attacked(board, king_pos, opponent(color))

def _apply_move(board: dict, src: tuple, dst: tuple,
                en_passant: tuple, castling: dict) -> tuple:
    """Returns (new_board, new_en_passant, new_castling, promotion_needed)."""
    new_board = dict(board)
    piece = new_board[src]
    color = color_of(piece)
    ptype = piece[1]
    new_ep = None
    new_castling = {
        "w": dict(castling.get("w", {})),
        "b": dict(castling.get("b", {})),
    }
    promotion = False

    # En passant capture
    if ptype == "P" and dst == en_passant:
        cap_row = src[0]
        new_board[(cap_row, dst[1])] = None

    # Double pawn push → set en passant
    if ptype == "P" and abs(dst[0] - src[0]) == 2:
        new_ep = ((src[0] + dst[0]) // 2, src[1])

    # Castling king move
    if ptype == "K":
        back = 7 if color == "w" else 0
        if dst == (back, 6):  # kingside
            new_board[(back, 5)] = new_board.pop((back, 7), None)
            new_board[(back, 7)] = None
        elif dst == (back, 2):  # queenside
            new_board[(back, 3)] = new_board.pop((back, 0), None)
            new_board[(back, 0)] = None
        new_castling[color] = {"K": False, "Q": False}

    # Rook moves invalidate castling
    if ptype == "R":
        back = 7 if color == "w" else 0
        if src == (back, 7): new_castling[color]["K"] = False
        if src == (back, 0): new_castling[color]["Q"] = False

    new_board[dst] = piece
    new_board[src] = None

    # Pawn promotion
    if ptype == "P" and (dst[0] == 0 or dst[0] == 7):
        promotion = True

    return new_board, new_ep, new_castling, promotion

def has_any_legal_move(board: dict, color: str, en_passant, castling: dict) -> bool:
    for pos, piece in board.items():
        if piece and color_of(piece) == color:
            if get_legal_moves(board, pos, color, en_passant, castling):
                return True
    return False

# ─────────────────────────────────────────────
#  GRAPHICS RENDERING
# ─────────────────────────────────────────────
class ChessGraphics:
    def __init__(self):
        self.win = GraphWin("♟ Python Chess", WIN_W, WIN_H)
        self.win.setBackground(color_rgb(26, 26, 46))
        self._drawn_objects: list = []   # track all drawn objects
        self._piece_objects: dict = {}   # (row,col) -> [graphics objects]
        self._square_rects: dict = {}    # (row,col) -> Rectangle
        self._overlay_objects: list = []

    def _clear_overlays(self):
        for obj in self._overlay_objects:
            obj.undraw()
        self._overlay_objects = []

    def draw_board(self):
        # Draw squares
        for row in range(8):
            for col in range(8):
                x1 = OFFSET + col * SQUARE
                y1 = OFFSET + row * SQUARE
                rect = Rectangle(Point(x1, y1), Point(x1+SQUARE, y1+SQUARE))
                fill = LIGHT_SQ if (row + col) % 2 == 0 else DARK_SQ
                rect.setFill(fill)
                rect.setOutline(fill)
                rect.draw(self.win)
                self._square_rects[(row, col)] = rect

        # Rank labels (1-8) and file labels (a-h)
        files = list("abcdefgh")
        for i in range(8):
            # File letters
            lbl = Text(Point(OFFSET + i*SQUARE + SQUARE//2, OFFSET + 8*SQUARE + 18),
                       files[i])
            lbl.setTextColor(TEXT_COLOR)
            lbl.setSize(11)
            lbl.draw(self.win)
            # Rank numbers
            lbl2 = Text(Point(OFFSET - 18, OFFSET + (7-i)*SQUARE + SQUARE//2),
                        str(i+1))
            lbl2.setTextColor(TEXT_COLOR)
            lbl2.setSize(11)
            lbl2.draw(self.win)

    def draw_pieces(self, board: dict):
        # Undraw old pieces
        for objs in self._piece_objects.values():
            for o in objs:
                o.undraw()
        self._piece_objects = {}

        for (row, col), piece in board.items():
            if piece:
                self._draw_piece(row, col, piece)

    def _draw_piece(self, row: int, col: int, piece: str):
        cx, cy = square_to_pixel(row, col)
        sym = PIECE_SYMBOLS.get(piece, "?")
        color = PIECE_COLORS[piece[0]]

        # Shadow for white pieces
        if piece[0] == "w":
            shadow = Text(Point(cx+2, cy+2), sym)
            shadow.setTextColor("#555555")
            shadow.setSize(36)
            shadow.draw(self.win)
            self._piece_objects.setdefault((row, col), []).append(shadow)

        t = Text(Point(cx, cy), sym)
        t.setTextColor(color)
        t.setSize(36)
        t.draw(self.win)
        self._piece_objects.setdefault((row, col), []).append(t)

    def highlight_square(self, row: int, col: int, color: str = HIGHLIGHT):
        x1 = OFFSET + col * SQUARE
        y1 = OFFSET + row * SQUARE
        rect = Rectangle(Point(x1, y1), Point(x1+SQUARE, y1+SQUARE))
        rect.setFill(color)
        rect.setOutline(color)
        rect.draw(self.win)
        self._overlay_objects.append(rect)
        # Redraw piece on top
        piece = None
        for objs in [self._piece_objects.get((row, col), [])]:
            for o in objs:
                o.undraw()
                o.draw(self.win)

    def highlight_last_move(self, src: tuple, dst: tuple):
        for sq in [src, dst]:
            if sq:
                self.highlight_square(sq[0], sq[1], "#aaa23a")

    def show_legal_dots(self, moves: list, board: dict):
        for (r, c) in moves:
            cx, cy = square_to_pixel(r, c)
            if board.get((r, c)):
                # capture ring
                ring = Circle(Point(cx, cy), SQUARE//2 - 4)
                ring.setFill("")
                ring.setOutline("#44AA44")
                ring.setWidth(4)
                ring.draw(self.win)
                self._overlay_objects.append(ring)
            else:
                dot = Circle(Point(cx, cy), 12)
                dot.setFill("#44AA44")
                dot.setOutline("#44AA44")
                draw_obj = dot
                draw_obj.draw(self.win)
                self._overlay_objects.append(draw_obj)

    def show_check(self, board: dict, color: str):
        for (row, col), piece in board.items():
            if piece == f"{color}K":
                self.highlight_square(row, col, "#CC3333")

    def set_status(self, msg: str, color: str = TEXT_COLOR):
        # Clear old status
        for obj in getattr(self, '_status_objs', []):
            obj.undraw()
        self._status_objs = []

        bg = Rectangle(Point(0, WIN_H - 50), Point(WIN_W, WIN_H))
        bg.setFill(color_rgb(16, 21, 46))
        bg.setOutline(color_rgb(16, 21, 46))
        bg.draw(self.win)
        self._status_objs.append(bg)

        t = Text(Point(WIN_W // 2, WIN_H - 25), msg)
        t.setTextColor(color)
        t.setSize(14)
        t.draw(self.win)
        self._status_objs.append(t)

    def get_click(self) -> tuple:
        pt = self.win.getMouse()
        return pt.getX(), pt.getY()

    def prompt_promotion(self) -> str:
        """Simple dialog — click one of four pieces."""
        choices = ["Q", "R", "B", "N"]
        labels  = ["Queen", "Rook", "Bishop", "Knight"]
        objs = []

        bg = Rectangle(Point(WIN_W//2 - 180, WIN_H//2 - 50),
                       Point(WIN_W//2 + 180, WIN_H//2 + 50))
        bg.setFill(color_rgb(30, 30, 60))
        bg.setOutline("white")
        bg.draw(self.win)
        objs.append(bg)

        title = Text(Point(WIN_W//2, WIN_H//2 - 30), "Promote pawn — click a piece:")
        title.setTextColor("white")
        title.setSize(12)
        title.draw(self.win)
        objs.append(title)

        positions = [WIN_W//2 - 120, WIN_W//2 - 40, WIN_W//2 + 40, WIN_W//2 + 120]
        rects = []
        for i, (ch, lbl, px) in enumerate(zip(choices, labels, positions)):
            r = Rectangle(Point(px-30, WIN_H//2-10), Point(px+30, WIN_H//2+35))
            r.setFill(color_rgb(50, 50, 90))
            r.setOutline("white")
            r.draw(self.win)
            objs.append(r)
            rects.append((px, r))
            t = Text(Point(px, WIN_H//2+12), ch)
            t.setTextColor("white")
            t.setSize(20)
            t.draw(self.win)
            objs.append(t)

        chosen = "Q"
        while True:
            pt = self.win.getMouse()
            px_click, py_click = pt.getX(), pt.getY()
            for i, (px, _) in enumerate(rects):
                if abs(px_click - px) < 30 and WIN_H//2-10 < py_click < WIN_H//2+35:
                    chosen = choices[i]
                    break
            else:
                continue
            break

        for o in objs:
            o.undraw()
        return chosen

    def close(self):
        self.win.close()


# ─────────────────────────────────────────────
#  GAME STATE  (all held in dictionaries/lists)
# ─────────────────────────────────────────────
class ChessGame:
    def __init__(self):
        self.board: dict       = make_initial_board()
        self.turn: str         = "w"           # "w" or "b"
        self.en_passant: tuple = None          # square behind pawn that double-pushed
        self.castling: dict    = {             # castling rights
            "w": {"K": True, "Q": True},
            "b": {"K": True, "Q": True},
        }
        self.selected: tuple   = None          # currently selected square
        self.legal_moves: list = []
        self.last_move: tuple  = None          # (src, dst)
        self.status: str       = "White's turn"
        self.game_over: bool   = False
        self.captured: dict    = {"w": [], "b": []}   # captured pieces per side
        self.gfx = ChessGraphics()

    # ── Main loop ──────────────────────────────
    def run(self):
        self.gfx.draw_board()
        self.gfx.draw_pieces(self.board)
        self.gfx.set_status(self.status)

        while True:
            try:
                x, y = self.gfx.get_click()
            except GraphicsError:
                break   # window closed

            if self.game_over:
                break

            row, col = pixel_to_square(x, y)
            if row == -1:
                continue

            self._handle_click(row, col)

        # Game over — wait for final click
        if self.game_over:
            try:
                self.gfx.win.getMouse()
            except:
                pass
        self.gfx.close()

    # ── Click handler ──────────────────────────
    def _handle_click(self, row: int, col: int):
        piece = self.board.get((row, col))

        if self.selected is None:
            # Select a piece
            if piece and color_of(piece) == self.turn:
                self.selected = (row, col)
                self.legal_moves = get_legal_moves(
                    self.board, self.selected, self.turn,
                    self.en_passant, self.castling)
                self._redraw()
        else:
            # Try to move
            if (row, col) in self.legal_moves:
                self._do_move(self.selected, (row, col))
            elif piece and color_of(piece) == self.turn:
                # Reselect
                self.selected = (row, col)
                self.legal_moves = get_legal_moves(
                    self.board, self.selected, self.turn,
                    self.en_passant, self.castling)
                self._redraw()
            else:
                self.selected = None
                self.legal_moves = []
                self._redraw()

    def _do_move(self, src: tuple, dst: tuple):
        captured = self.board.get(dst)
        if captured:
            self.captured[opponent(self.turn)].append(captured)

        new_board, new_ep, new_castling, promotion = _apply_move(
            self.board, src, dst, self.en_passant, self.castling)

        if promotion:
            self.gfx.draw_pieces(new_board)
            choice = self.gfx.prompt_promotion()
            new_board[dst] = f"{self.turn}{choice}"

        self.board     = new_board
        self.en_passant = new_ep
        self.castling  = new_castling
        self.last_move = (src, dst)
        self.selected  = None
        self.legal_moves = []

        # Switch turns
        self.turn = opponent(self.turn)

        # Check game state
        in_check = _king_in_check(self.board, self.turn)
        has_moves = has_any_legal_move(self.board, self.turn,
                                       self.en_passant, self.castling)
        turn_name = "White" if self.turn == "w" else "Black"

        if not has_moves:
            if in_check:
                winner = "Black" if self.turn == "w" else "White"
                self.status = f"Checkmate! {winner} wins! 🏆  Click to exit."
            else:
                self.status = "Stalemate! Draw. Click to exit."
            self.game_over = True
        elif in_check:
            self.status = f"{turn_name} is in CHECK!"
        else:
            self.status = f"{turn_name}'s turn"

        self._redraw()

    # ── Redraw everything ──────────────────────
    def _redraw(self):
        self.gfx._clear_overlays()
        self.gfx.draw_board()

        # Highlight last move
        if self.last_move:
            self.gfx.highlight_last_move(*self.last_move)

        # Highlight selected
        if self.selected:
            self.gfx.highlight_square(self.selected[0], self.selected[1], HIGHLIGHT)

        # Show check
        if _king_in_check(self.board, self.turn):
            self.gfx.show_check(self.board, self.turn)

        # Draw pieces
        self.gfx.draw_pieces(self.board)

        # Legal move dots
        if self.selected and self.legal_moves:
            self.gfx.show_legal_dots(self.legal_moves, self.board)

        # Status bar
        color = "#FF6666" if "check" in self.status.lower() or "mate" in self.status.lower() else TEXT_COLOR
        self.gfx.set_status(self.status, color)


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    game = ChessGame()
    game.run()
