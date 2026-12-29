import Renderer
import PlanetColors as Colors

PIECE_LIGHT_COLOR = Colors.Colors.get("WHITE")
PIECE_DARK_COLOR = Colors.Colors.get("BLACK")

# eg. PieceImages.get("ROOK")
# Chess only has exactly 6 pieces
PieceImages = {
    "ROOK": Renderer.RookImage,
    "KNIGHT": Renderer.KnightImage,
    "BISHOP": Renderer.BishopImage,
    "KING": Renderer.KingImage,
    "QUEEN": Renderer.QueenImage,
    "PAWN": Renderer.PawnImage
}

PieceColors = {
    "LIGHT": PIECE_LIGHT_COLOR,
    "DARK": PIECE_DARK_COLOR
}

class Board:

    def __init__(self):
        self.Pieces = {} # {"A1" : ["DARK", "ROOK"]}
        self.InitialBoard = {} ## This will store the initial board with no moves yet so that
        ## Tracking of the board state can commence

    def AddPiece(self, FileRank, Color, Piece):
        self.Pieces[FileRank] = [Color, Piece]

    def DeletePiece(self, FileRank):
        if self.Pieces.get(FileRank) is not None:
            del self.Pieces[FileRank]

    def GetPiece(self, FileRank):
        return self.Pieces.get(FileRank)

    def GetPieceImage(self, FileRank):
        Piece = self.GetPiece(FileRank)

        try:
            return PieceImages[Piece[1]]
        except Exception:
            Renderer.PawnImage

    def GetPieceColor(self, FileRank):
        Piece = self.GetPiece(FileRank)

        if Piece is None:
            return None

        return PieceColors[Piece[0]]

    def IsOccupied(self, FileRank):
        return FileRank in self.Pieces

    def GetPieceColorName(self, FileRank):
        piece = self.GetPiece(FileRank)
        return None if piece is None else piece[0]

    def GetPieceType(self, FileRank):
        piece = self.GetPiece(FileRank)
        return None if piece is None else piece[1]

    def MovePiece(self, Source, Destination):
        piece = self.Pieces.pop(Source, None)
        if piece is not None:
            self.Pieces[Destination] = piece
        return piece # ["DARK", "KNIGHT"]

    def GetPiecesByColor(self, Color):
        # Color can be "LIGHT" or "DARK", the function will return
        # basically the whole self.Pieces except only the color you have
        # specified
        return {sq: p for sq, p in self.Pieces.items() if p[0] == Color}

    def GetWholeBoard(self):
        return self.Pieces

    def SetWholeBoard(self, BoardState):
        self.Pieces = BoardState





