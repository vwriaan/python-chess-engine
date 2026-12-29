from ursina import *

import Renderer
import PlanetColors as Colors # todo - change to Colors


from tkinter import *
from tkinter import messagebox

import ChessAI

import threading

AI_Thinking = False
AI_Result = None



def AIWorker(BoardState):
    global AI_Result

    ChessAI.ReceiveBoard(BoardState)
    AI_Result = ChessAI.ReceiveBoardOut()

    print(BoardState, AI_Result)

    if AI_Result is None:
        root = Tk()
        root.title("You Win")
        root.geometry("380x440")

        # Title Label

        title_label = Label(
        root,
        text="You Win!",
        font=("Arial", 18, "bold")
        )

        title_label.pack(pady=20)

        root.mainloop()




def StartAI(BoardState):
    global AI_Thinking, AI_Result

    AI_Thinking = True
    AI_Result = None

    threading.Thread(
        target=AIWorker,
        args=(BoardState,),
        daemon=True
    ).start()

def CheckAI():
    global AI_Thinking, AI_Result

    if AI_Thinking and AI_Result is not None:


        BoardNew = AI_Result

        # Cheap way to receive the whole board again is just to delete everything and "paste" everything from the
        # AI_Result variable

        for File in "ABCDEFGH":
            for Rank in range(1, 9):
                DeletePiece(f"{File}{Rank}")

        for Tile in BoardNew:
            AddPiece(
                Tile,
                BoardNew[Tile][1],
                BoardNew[Tile][0]
            )

        AI_Result = None
        AI_Thinking = False



window.borderless = False
window.size = (Renderer.WIN_WIDTH, Renderer.WIN_HEIGHT)


app = Ursina(title="DeepRed")

camera.orthographic = True
camera.fov = Renderer.FOV

screen = Renderer.NewScreen()



## Constants
SCREEN_MIDDLE_X = 0
SCREEN_MIDDLE_Y = 0
BOARD_TILE_SIZE = 32
PIECE_SIZE = 32
BOARD_LIGHT_COLOR = Colors.Colors.get("LIGHT_GREY")
BOARD_DARK_COLOR = Colors.Colors.get("NAVY")

PIECE_LIGHT_COLOR = Colors.Colors.get("WHITE")
PIECE_DARK_COLOR = Colors.Colors.get("BLACK")

TOP_OF_MENU = 169
MENU_HEIGHT = 15
LEFT = -300


Screen_needs_update = False

from Board import Board as BoardClass
GameBoard = BoardClass()

BoardClicked = [] # This list will hold the last few Squares in Algebraic format that have been clicked with the mouse
# Will be used to determine if the next click is a "from" or a "to" click, and if it is legal.

## Predefined Preset setter functions

def DrawChessBoard():
    global Screen_needs_update
    global SCREEN_MIDDLE_X,SCREEN_MIDDLE_Y,BOARD_TILE_SIZE,BOARD_LIGHT_COLOR,BOARD_DARK_COLOR,PIECE_LIGHT_COLOR,PIECE_DARK_COLOR
    Renderer.DrawChessBoard(Renderer.XCoordToScreen(SCREEN_MIDDLE_X),
        Renderer.YCoordToScreen(SCREEN_MIDDLE_Y),
        BOARD_TILE_SIZE,
        BOARD_LIGHT_COLOR,
        BOARD_DARK_COLOR
    )
    Screen_needs_update = True

def AddPiece(FileRank, PieceType, Color): # I have flipped the order from "FileRank, Color, PieceType" to "..., Piecetype, Color"
    global Screen_needs_update
    # We first just add the piece to the GameBoard object; then we render it ont the board
    GameBoard.AddPiece(FileRank, Color, PieceType)

    RenderColor = PIECE_LIGHT_COLOR if Color == "LIGHT" else PIECE_DARK_COLOR
    PieceImg = GameBoard.GetPieceImage(FileRank)

    # We clear the single tile before we put the piece on there; bc if there was already a piece it would
    # paint the new piece atop the old one, which is not what we wanted
    Renderer.ClearSingleTile(
        Renderer.XCoordToScreen(SCREEN_MIDDLE_X),
        Renderer.YCoordToScreen(SCREEN_MIDDLE_Y),
        BOARD_TILE_SIZE, FileRank, BOARD_LIGHT_COLOR, BOARD_DARK_COLOR
    )

    # We draw the piece on the board w/ the Renderer
    Renderer.DrawPieceInBuffFileRank(
        Renderer.XCoordToScreen(SCREEN_MIDDLE_X),
        Renderer.YCoordToScreen(SCREEN_MIDDLE_Y),
        PIECE_SIZE, FileRank, PieceImg, RenderColor
    )
    Screen_needs_update = True


def DeletePiece(FileRank):
    # We simply erase the tile in the GameBoard as well as re-paint the tile w/ the renderer
    # Order does not matter here since we only need one piece of data, the FileRank
    global Screen_needs_update
    Renderer.ClearSingleTile(
        Renderer.XCoordToScreen(SCREEN_MIDDLE_X),
        Renderer.YCoordToScreen(SCREEN_MIDDLE_Y),
        BOARD_TILE_SIZE, FileRank, BOARD_LIGHT_COLOR, BOARD_DARK_COLOR
    )
    GameBoard.DeletePiece(FileRank)
    Screen_needs_update = True

def CoordsToAlgebraic(x, y):
    global SCREEN_MIDDLE_X, SCREEN_MIDDLE_Y, BOARD_TILE_SIZE

    file_offset = (x - SCREEN_MIDDLE_X) // BOARD_TILE_SIZE  # 0 -> E, -4 -> A, +3 -> H
    rank_offset = (y - SCREEN_MIDDLE_Y) // BOARD_TILE_SIZE  # 0 -> 5, same pattern as file

    if not (-4 <= file_offset <= 3) or not (-4 <= rank_offset <= 3):
        return None

    File = chr(ord('E') + file_offset)
    Rank = str(5 + rank_offset)
    ##print(File, Rank)
    return File + Rank

def PieceChooseMenu():
    global BOARD_TILE_SIZE

    selected_piece = "QUEEN"

    def choose_piece(piece):
        nonlocal selected_piece
        selected_piece = piece
        root.destroy()

    root = Tk()
    root.title("Select Piece to Promote to...")
    root.geometry("380x440")

    # Title Label
    title_label = Label(
    root,
    text="Select Piece to Promote To",
    font=("Arial", 18, "bold")
    )
    title_label.pack(pady=20)

    # Piece Buttons
    Button(
    root,
    text="Queen",
    font=("Arial", 16),
    width=15,
    height=2,
    command=lambda: choose_piece("QUEEN")
    ).pack(pady=10)

    Button(
    root,
    text="Rook",
    font=("Arial", 16),
    width=15,
    height=2,
    command=lambda: choose_piece("ROOK")
    ).pack(pady=10)

    Button(
    root,
    text="Bishop",
    font=("Arial", 16),
    width=15,
    height=2,
    command=lambda: choose_piece("BISHOP")
    ).pack(pady=10)

    Button(
    root,
    text="Knight",
    font=("Arial", 16),
    width=15,
    height=2,
    command=lambda: choose_piece("KNIGHT")
    ).pack(pady=10)

    root.mainloop()

    return selected_piece


def GetAndSetPromotion(Destination):
    try:

        global PIECE_LIGHT_COLOR, PIECE_DARK_COLOR

        ## The piece has already been "moved" to the destination (the pawn)
        ## That is why we are not using source but only destination

        DestinationPieceType = GameBoard.GetPieceType(Destination)
        DestinationRank = int(Destination[1])
        PieceColor = GameBoard.GetPieceColor(Destination)

        if (DestinationPieceType == "PAWN") and (DestinationRank == 8):

            PromotionPieceType = PieceChooseMenu()

            if PieceColor == PIECE_LIGHT_COLOR:
                AddPiece(Destination, PromotionPieceType, "LIGHT")
            else:
                AddPiece(Destination, PromotionPieceType, "DARK")

            print(Destination, PromotionPieceType, PieceColor)


    except Exception as e:
        print(e)


def DetectCastling(Source, Destination):

    ## There is only 2 moves that indicate white is trying to castle:
    ## E1->G1 , where H1 is a rook
    ## E1->C1 , where A1 is a rook
    ## En kyk of dit White is asb

    # For the user I will not be doing any validation to determine if the King or Rook has been moved;
    # This function is simply for the detection of a castle; NOT move validation.

    print(GameBoard.GetPieceColorName(Destination))
    print(Source, Destination, GameBoard.GetPiece("H1"), sep="\n")

    if GameBoard.GetPieceColorName(Destination) == "LIGHT":
        if Source == "E1" and Destination == "G1" and GameBoard.GetPiece("H1") == ["LIGHT", "ROOK"]:
            print("King was castled at white's side -> Kingside")
            AddPiece("F1", "ROOK", "LIGHT")
            DeletePiece("H1")

        if Source == "E1" and Destination == "C1" and GameBoard.GetPiece("A1") == ["LIGHT", "ROOK"]:
            print("King was castled at white's side -> Queenside")
            AddPiece("D1", "ROOK", "LIGHT")
            DeletePiece("A1")


def DetectEnPassant(Source, Destination):
    try:

        ## My white pawn must initially be on file a - h , and rank 5
        ## The opponent's black pawn must be directly next to my pawn

        ## If my piece moves to his file, and his rank + 1, remove his peice


        MyPieceSourceFile = Source[0]
        MyPieceSourceRank = int(Source[1])

        MyPieceDestFile = Destination[0]
        MyPieceDestRank = int(Destination[1])

        OpponentPawnPos = ""
        DarkPawnNextToMineInitial = False

        ## En passant requires my pawn to start on rank 5
        if MyPieceSourceRank == 5:
            ## Check the adjacent files on rank 5
            if GameBoard.GetPiece(chr(ord(MyPieceSourceFile) + 1) + "5") == ["DARK", "PAWN"]:
                DarkPawnNextToMineInitial = True
                OpponentPawnPos = chr(ord(MyPieceSourceFile) + 1) + "5"

            elif GameBoard.GetPiece(chr(ord(MyPieceSourceFile) - 1) + "5") == ["DARK", "PAWN"]:
                DarkPawnNextToMineInitial = True
                OpponentPawnPos = chr(ord(MyPieceSourceFile) - 1) + "5"

            ## Check if my move lands diagonally behind the opponent's pawn (rank 6)
            if DarkPawnNextToMineInitial and MyPieceDestFile == OpponentPawnPos[0] and MyPieceDestRank == 6:
                print(DarkPawnNextToMineInitial, MyPieceDestFile, OpponentPawnPos[0], MyPieceDestRank)
                DeletePiece(OpponentPawnPos)

    except Exception as e:
        print(e)

def AIMove(BoardState):



    ChessAI.ReceiveBoard(BoardState) ## {"A1" : ["LIGHT", "PAWN"]}

    BoardNew = ChessAI.ReceiveBoardOut()

    print(BoardNew)

    for file_char in "ABCDEFGH":
        for rank in range(1, 9):
            square = f"{file_char}{rank}"
            DeletePiece(square)  ## If the AI removes a piece, without this code we will never know. This ensures
        ## That only the exact pieces that the AI sends us back will actually be on the board

    for Tile in BoardNew:
        AddPiece(Tile, BoardNew.get(Tile)[1], BoardNew.get(Tile)[0])

def MenuClickHandler():

    global BoardClicked

    if Renderer.GetMouseClicked():



        mouseX, mouseY = Renderer.GetMousePosition()

        # Convert mouse coordinates to framebuffer coordinates.
        mouseX = Renderer.XCoordToScreen(mouseX)
        mouseY = Renderer.YCoordToScreen(mouseY)

        print(mouseX, mouseY)

        if mouseY < TOP_OF_MENU - MENU_HEIGHT: # Something other than the menu was clicked
            ClickedSquare = CoordsToAlgebraic(mouseX, mouseY)
            ## CoordsToAlgebraic(mouseX, mouseY)
            if ClickedSquare != None: ## If we click outside the board it should not halt the entire
                ## working of the program
                if len(BoardClicked) == 0: ## at this stage we are recording the first of 2 clicks .
                    ## Which means there are 0 previous stored clicks
                    ## If the second one is uninterrupted a move will be made
                    BoardClicked.append(ClickedSquare)
                elif len(BoardClicked) == 1:
                    if ClickedSquare == BoardClicked[0]:
                        # Dieselfde blokkie twee keer geklik -> Kanselleer seleksie!
                        print("Selection cancelled (clicked same square twice)")
                        BoardClicked = []
                    else:
                        # Verskillende blokkie -> Voeg by as bestemmingskuif
                        BoardClicked.append(ClickedSquare)
            else:
                # Clicked OFF the board!
                if len(BoardClicked) > 0:
                    print("Selection cancelled (clicked outside the board)")
                    BoardClicked = []


        if mouseY >= TOP_OF_MENU - MENU_HEIGHT: # was clicked inside the menu

            print("Menu is clicked")

            if (
                -300 <= mouseX < -185
            ):
                print("Load Preset is clicked")
                return "LoadPreset"

            elif (
                -185 <= mouseX < -10
            ):
                print("Create Simulation is clicked")
                return "CreateSimulation"

            elif (
                -10 <= mouseX < 130
            ):
                print("Toggle Trails is clicked")
                return "ToggleTrails"

def OpenMenu(MenuString):
    global Planet1, Planet2
    if MenuString == "LoadPreset":
        root = Tk()
        root.title("Load Preset")
        root.geometry("380x440")

        PresetFunctions = [
            Preset1,
            Preset2,
            Preset3,
            Preset4,
            Preset5,
            Preset6
        ]

        lblTitle = Label(
            root,
            text="Preset Loader",
            font=("Arial", 20)
        )
        lblTitle.grid(row=0, column=0, columnspan=2, pady=(10, 5))

        lblSubTitle = Label(
            root,
            text=(
                "This menu allows you to choose from a predetermined list\n"
                "to change the look, behaviour and configuration of the\n"
                "two objects / planets in empty space."
            ),
            font=("Arial", 9)
        )
        lblSubTitle.grid(row=1, column=0, columnspan=2, pady=(0, 15))

        # Preset buttons
        for i in range(6):
            row = i // 2
            column = i % 2

            btnPreset = Button(
                root,
                text=f"Preset {i + 1}",
                width=12,
                height=4,
                font=("Arial", 9),
                command=PresetFunctions[i]
            )

            btnPreset.grid(
                row=row + 2,
                column=column,
                padx=10,
                pady=10
            )

        root.mainloop()



    elif MenuString == "CreateSimulation":

        root = Tk()
        root.title("Create Simulation")
        root.geometry("400x630")


        lblTitle = Label(
            root,
            text="Create Simulation",
            font=("Arial", 20)
        )
        lblTitle.pack(pady=10)


        lblSubTitle = Label(
            root,
            text=(
                "Enter custom parameters for both objects.\n"
                "Values will be applied instantly."
            ),
            font=("Arial", 9)
        )
        lblSubTitle.pack(pady=5)


        # -------------------------
        # Planet Frames
        # -------------------------

        planet_frame = Frame(root)
        planet_frame.pack(pady=10)


        planet1_frame = Frame(planet_frame)
        planet1_frame.pack(
            side="left",
            padx=10
        )


        planet2_frame = Frame(planet_frame)
        planet2_frame.pack(
            side="left",
            padx=10
        )


        def make_field(frame, label_text, default):

            lbl = Label(
                frame,
                text=label_text
            )

            lbl.pack()

            entry = Entry(
                frame,
                width=20
            )

            entry.insert(
                0,
                str(default)
            )

            entry.pack(pady=3)

            return entry


        # -------------------------
        # Planet 1
        # -------------------------

        Label(
            planet1_frame,
            text="Planet 1",
            font=("Arial", 14)
        ).pack(pady=(10, 5))


        p1_x = make_field(
            planet1_frame,
            "X:",
            Planet1.getX()
        )

        p1_y = make_field(
            planet1_frame,
            "Y:",
            Planet1.getY()
        )

        p1_vx = make_field(
            planet1_frame,
            "Vx:",
            Planet1.getVx()
        )

        p1_vy = make_field(
            planet1_frame,
            "Vy:",
            Planet1.getVy()
        )

        p1_mass = make_field(
            planet1_frame,
            "Mass:",
            Planet1.Mass
        )

        p1_radius = make_field(
            planet1_frame,
            "Radius:",
            Planet1.Radius
        )

        p1_color = make_field(
            planet1_frame,
            "Color:",
            PlanetColors.getColorName(Planet1.Color)
        )


        # -------------------------
        # Planet 2
        # -------------------------

        Label(
            planet2_frame,
            text="Planet 2",
            font=("Arial", 14)
        ).pack(pady=(10, 5))


        p2_x = make_field(
            planet2_frame,
            "X:",
            Planet2.getX()
        )

        p2_y = make_field(
            planet2_frame,
            "Y:",
            Planet2.getY()
        )

        p2_vx = make_field(
            planet2_frame,
            "Vx:",
            Planet2.getVx()
        )

        p2_vy = make_field(
            planet2_frame,
            "Vy:",
            Planet2.getVy()
        )

        p2_mass = make_field(
            planet2_frame,
            "Mass:",
            Planet2.Mass
        )

        p2_radius = make_field(
            planet2_frame,
            "Radius:",
            Planet2.Radius
        )

        p2_color = make_field(
            planet2_frame,
            "Color:",
            PlanetColors.getColorName(Planet2.Color)
        )


        def ApplyValues():
            try:

                Planet1.setX(float(p1_x.get()))
                Planet1.setY(float(p1_y.get()))

                Planet1.setVx(float(p1_vx.get()))
                Planet1.setVy(float(p1_vy.get()))

                Planet1.Mass = float(p1_mass.get())
                Planet1.Radius = int(p1_radius.get())

                Planet1.Color = PlanetColors.Colors[
                    p1_color.get().upper()
                ]


                Planet2.setX(float(p2_x.get()))
                Planet2.setY(float(p2_y.get()))

                Planet2.setVx(float(p2_vx.get()))
                Planet2.setVy(float(p2_vy.get()))

                Planet2.Mass = float(p2_mass.get())
                Planet2.Radius = int(p2_radius.get())

                Planet2.Color = PlanetColors.Colors[
                    p2_color.get().upper()
                ]
            except:
                messagebox.showerror(
                    "Invalid Values",
                    "One or more values entered are invalid."
                )


        Button(
            root,
            text="Apply Values",
            command=ApplyValues
        ).pack(pady=15)


        root.mainloop()

    elif MenuString == "ToggleTrails":
        global ShowTrailsEnabled, TrailsBuffer
        TrailsBuffer = []
        ShowTrailsEnabled = not ShowTrailsEnabled



## Hier begin die actual Ursina rendering

Renderer.ClearBuff()


# Draw and Initialise Chess Board

DrawChessBoard()

## Draw all of the Pieces for the White Side

## Draw all of the pawns for the White side

for j in range(8):
    PawnLetter = chr(ord("A") + j)
    AddPiece(PawnLetter + "2", "PAWN", "LIGHT")

## Draw all of the rest of the pieces for the white side

AddPiece("A1", "ROOK", "LIGHT")
AddPiece("B1", "KNIGHT", "LIGHT")
AddPiece("C1", "BISHOP", "LIGHT")
AddPiece("D1", "QUEEN", "LIGHT")
AddPiece("E1", "KING", "LIGHT")
AddPiece("F1", "BISHOP", "LIGHT")
AddPiece("G1", "KNIGHT", "LIGHT")
AddPiece("H1", "ROOK", "LIGHT")


## Draw all of the Pieces for the Black Side

## Draw all of the pawns for the Black side

for j in range(8):
    PawnLetter = chr(ord("A") + j)
    AddPiece(PawnLetter + "7", "PAWN", "DARK")

## Draw all of the rest of the pieces for the black side

AddPiece("A8", "ROOK", "DARK")
AddPiece("B8", "KNIGHT", "DARK")
AddPiece("C8", "BISHOP", "DARK")
AddPiece("D8", "QUEEN", "DARK")
AddPiece("E8", "KING", "DARK")
AddPiece("F8", "BISHOP", "DARK")
AddPiece("G8", "KNIGHT", "DARK")
AddPiece("H8", "ROOK", "DARK")

## At this stage, the board has all of the initial pieces on it and nothing has been moved
## by either player yet

import os
os.system("cls")

##print(Board)
## Draw top Menu

## Draw the top UI menu bar, the light-grey rectangle is to distinguish the menu from the simulation
Renderer.DrawRectInBuff(Renderer.XCoordToScreen(LEFT), Renderer.YCoordToScreen(TOP_OF_MENU), Renderer.EFF_WIDTH, MENU_HEIGHT, Colors.Colors.get("LIGHT_GREY"))
Renderer.PrintString(Renderer.XCoordToScreen(LEFT), Renderer.YCoordToScreen(TOP_OF_MENU - 3), "New Game...")
Renderer.PrintString(Renderer.XCoordToScreen(-175), Renderer.YCoordToScreen(TOP_OF_MENU - 3), "Load FEN...")
Renderer.PrintString(Renderer.XCoordToScreen(0), Renderer.YCoordToScreen(TOP_OF_MENU - 3), "Undo Last Move...")

# Update framebuffer

def update():
    global Screen_needs_update, BoardClicked, Board



    MenuAction = MenuClickHandler()

    if MenuAction:
        OpenMenu(MenuAction)

    if len(BoardClicked) % 2 == 0 and len(BoardClicked) >= 2:
        Source, Destination = BoardClicked[-2], BoardClicked[-1]
        PieceType = GameBoard.GetPieceType(Source)
        if PieceType is not None:



            AddPiece(Destination, PieceType, "LIGHT")
            DeletePiece(Source)

            GetAndSetPromotion(Destination)
            DetectCastling(Source, Destination)
            DetectEnPassant(Source, Destination)

            print("Now Its the AI's turn...")
            StartAI(GameBoard.GetWholeBoard().copy())
        BoardClicked = []

    CheckAI()

    if Screen_needs_update:
        screen.texture = Renderer.UpdateScreen()

        print(BoardClicked)

        Screen_needs_update = False


app.run()