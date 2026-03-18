# ♟️ Chess Game — Python
**Course:** CMPT 103 — Intro to Computing  
**Institution:** MacEwan University  
**Status:** ✅ Completed

## Overview
A fully functional graphical chess game built in Python using John Zelle's 
graphics.py library. The game implements complete chess rules including all 
special moves, check/checkmate detection, and a clean visual interface.

## Features
- Full legal move generation for all pieces
- Check and checkmate detection
- Stalemate detection
- Castling (kingside and queenside)
- En passant captures
- Pawn promotion with piece selection dialog
- Legal move highlighting (green dots)
- Last move highlighting
- Check highlighting (red king square)
- Status bar showing current turn and game state
- Unicode chess piece symbols

## Technologies Used
- **Python** — Core programming language
- **graphics.py** — John Zelle's graphics library for GUI rendering
- **Python Dictionaries** — Board state representation

## Project Structure

    chess_game.py          # Main game file (single file project)

    Key sections:
    ├── Constants           # Board dimensions, colors
    ├── Piece Symbols       # Unicode chess pieces dictionary
    ├── Board Setup         # Initial board state using dictionaries
    ├── Move Generation     # Legal move rules for all pieces
    ├── ChessGraphics       # All rendering and UI logic
    └── ChessGame           # Game state and main loop

## Requirements
- Python 3.x
- graphics.py (John Zelle's library)

## How to Run

    # Step 1 - Download graphics.py
    # Get it from: https://mcsp.wartburg.edu/zelle/python/

    # Step 2 - Place graphics.py in the same folder as chess_game.py

    # Step 3 - Run the game
    python chess_game.py

## How to Play
- Click a piece to select it — green dots show legal moves
- Click a highlighted square to move
- Click another own piece to reselect
- Pawn promotion triggers a piece selection dialog
- Game ends on checkmate or stalemate

## Chess Rules Implemented
- All standard piece movements (King, Queen, Rook, Bishop, Knight, Pawn)
- Castling (kingside and queenside) with all conditions checked
- En passant captures
- Pawn promotion to Queen, Rook, Bishop, or Knight
- Check detection and filtering illegal moves
- Checkmate and stalemate detection

## Key Learnings
- Python object-oriented programming
- Dictionary-based data structures for board state
- Game loop design and event handling
- Graphics programming with Python
- Chess rule implementation and move validation
- Separation of game logic and rendering
