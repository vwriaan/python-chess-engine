
import math

InternalBoard = {}
'''{ "A1" : ["LIGHT", "ROOK"]}'''

## We can , after every AI move (since we just care about our own pieces because we cannot move White in any case)
## , just record the "MoveFrom" and "MoveTo" into the TilesChanged set,
## Then we can know which tiles have been altered

TilesChanged = set()
PrevTilesChanged = TilesChanged.copy() # This is for En Passant, as the opponent pawn must have been moved on the Previous move

BoardSnapshot = InternalBoard.copy()

WhiteInCheckCounter = 0 # the AI at this stage almost wins but Draws via repeated
# checking instead of doing another move. This variable tries to remedy this

class Move:
    '''
    getFromRank, getToRank -> int
    getFromFile, getToFile -> char
    getFrom, getTo -> FileRank -> "B3"
    '''
    def __init__(self, MoveFrom, MoveTo, MoveFromFile, MoveFromRank, MoveToFile, MoveToRank):
        self.MoveFrom = MoveFrom
        self.MoveTo = MoveTo
        self.MoveFromFile = MoveFromFile
        self.MoveFromRank = MoveFromRank
        self.MoveToFile = MoveToFile
        self.MoveToRank = MoveToRank

    def getFrom(self):
        return self.MoveFrom

    def getTo(self):
        return self.MoveTo

    def getFromFile(self):
        return self.MoveFromFile[0]

    def getFromRank(self):
        return int(self.MoveFromRank)

    def getToFile(self):
        return self.MoveToFile[0]

    def getToRank(self):
        return int(self.MoveToRank)

# Moenie vergeet nie; jy kan ook se InternalBoard.get(MoveObj.xyz)
# jy hoef nie net te se MoveObj nie

def CheckPawnMove(MoveObj): ## eg. "A1", "E5"

    NormalValid = False
    CaptureValid = False



    def NothingInTheWayStraight():
        if MoveObj.getFromRank() == 7:
            if MoveObj.getToRank() == 5: ## 2-square jump
                return InternalBoard.get(MoveObj.getFromFile() + "6") is None and InternalBoard.get(MoveObj.getFromFile() + "5") is None
            elif MoveObj.getToRank() == 6: ## 1-square step
                return InternalBoard.get(MoveObj.getFromFile() + "6") is None
        else:
            return InternalBoard.get(MoveObj.getFromFile() + str(MoveObj.getFromRank() - 1)) is None

    if MoveObj.getFromRank() == 7: ## The pawn is still in the starting position
        if (MoveObj.getToRank() == 6 or MoveObj.getToRank() == 5) and (MoveObj.getFromFile() == MoveObj.getToFile()) and NothingInTheWayStraight():
            NormalValid = True
    elif (MoveObj.getToRank() == MoveObj.getFromRank() - 1) and (MoveObj.getFromFile() == MoveObj.getToFile()) and NothingInTheWayStraight():
            NormalValid = True

    ## Capturing - bottom right or bottom left
    if (MoveObj.getToRank() == MoveObj.getFromRank() - 1) and (abs(ord(MoveObj.getToFile()) - ord(MoveObj.getFromFile())) == 1) and (InternalBoard.get(MoveObj.getTo()) is not None):
        ## I added the last "and" so that we cannot capture something that is completely empty.
        CaptureValid = True

    return NormalValid or CaptureValid

def CheckKnightMove(MoveObj):
    ## The knight moves are easy, capturing and moving is the same ... the only consideration is if you are capturing,
    ## Just make sure the piece is not dark (friendly fire checking) -- Now done seperately in CheckMoveLegality function


    RankDiff = abs(MoveObj.getFromRank() - MoveObj.getToRank())
    FileDiff = abs(ord(MoveObj.getFromFile()) - ord(MoveObj.getToFile()))

    return (RankDiff * FileDiff) == 2


def CheckKingMove(MoveObj):
    global InternalBoard
    ## The king is also relatviely straightforward; it can just move one square in any direction at a time
    ## And capturing and moving is exactly the same

    # Explicit safety to avoid capturing enemy king

    if InternalBoard.get(MoveObj.getTo()) == ["LIGHT", "KING"]:
        return False

    RankDiff = abs(MoveObj.getFromRank() - MoveObj.getToRank())
    FileDiff = abs(ord(MoveObj.getFromFile()) - ord(MoveObj.getToFile()))


    if (FileDiff <= 1) and (RankDiff <= 1): ## Invalidating if the piece is moving to its own square is done in the master CheckMoveLegality() function
        ## The statement checks if we are moving "at most" 1 in both directions
        return True

    return False

def CheckRookMove(MoveObj):
    ## Rooks move in straight lines only (same file OR same rank), and nothing may be in the way.
    ## Capturing and moving is the same; friendly fire is checked separately in CheckMoveLegality.

    FromFile = MoveObj.getFromFile()
    ToFile = MoveObj.getToFile()
    FromRank = MoveObj.getFromRank()
    ToRank = MoveObj.getToRank()

    def NothingInTheWay():
        ## Only checks the squares strictly between start and destination
        if FromFile == ToFile:
            for Rank in range(min(FromRank, ToRank) + 1, max(FromRank, ToRank)):
                if InternalBoard.get(FromFile + str(Rank)) is not None:
                    return False
        else:
            for File in range(min(ord(FromFile), ord(ToFile)) + 1, max(ord(FromFile), ord(ToFile))):
                if InternalBoard.get(chr(File) + str(FromRank)) is not None:
                    return False
        return True

    SameFile = FromFile == ToFile
    SameRank = FromRank == ToRank

    return (SameFile != SameRank) and NothingInTheWay()

def CheckBishopMove(MoveObj):
    ## Bishops move diagonally only (file and rank change by the same amount), and nothing may be in the way.
    ## Capturing and moving is the same; friendly fire is checked separately in CheckMoveLegality.

    FromFile = ord(MoveObj.getFromFile())
    ToFile = ord(MoveObj.getToFile())
    FromRank = MoveObj.getFromRank()
    ToRank = MoveObj.getToRank()

    FileDiff = abs(ToFile - FromFile)
    RankDiff = abs(ToRank - FromRank)

    if FileDiff != RankDiff or FileDiff == 0: ## Not a diagonal, or not moving at all
        return False

    ## The direction of travel on each axis (+1 or -1)
    FileStep = 1 if ToFile > FromFile else -1
    RankStep = 1 if ToRank > FromRank else -1

    ## Only checks the squares strictly between start and destination
    for Offset in range(1, FileDiff):
        if InternalBoard.get(chr(FromFile + Offset * FileStep) + str(FromRank + Offset * RankStep)) is not None:
            return False

    return True

def CheckValidPromotion(MoveObj, PieceType): # -> take note, this function has an additional parameter which should be passed

    global InternalBoard;

    ## Basically The piece on PieceFrom needs to be a pawn,
    ## On Rank 2, there must be nothing on rank 1
    ## And PieceType must be a Rook, Bishop, Knight, or Queen

    # this function does not have the Friendly-fire, empty-movefrom, or In Check after move protections
    # that the "normal" moves have in CheckMoveLegality have. So i have to implement it here
    # Future TODO -> In CheckMoveLegality combine the "Special" and "Normal"
    # Friendly-fire, empty-movefrom, or In Check after move protections

    if InternalBoard.get(MoveObj.getFrom()) == None:
        return False

    if not InternalBoard.get(MoveObj.getFrom()) == ["DARK", "PAWN"]:
        return False

    if not CheckPawnMove(MoveObj):
        return False

    if MoveObj.getFromRank() != 2:
        return False


    if PieceType not in ["ROOK", "BISHOP", "KNIGHT", "QUEEN"]:
        return False

    if InternalBoard.get(MoveObj.getTo()) is not None and InternalBoard.get(MoveObj.getTo())[0] == "DARK":
        return False

    InternalBoardCopy = InternalBoard.copy() # this is to know if the move will be illegal via
    # the AI being in check after you Promote

    del InternalBoardCopy[MoveObj.getFrom()]
    InternalBoardCopy[MoveObj.getTo()] = ["DARK", PieceType]

    if AIInCheck(InternalBoardCopy)[0]:
        return False

    return True

def AIInCheck(InternalBoard):
    ## First we need to look if there is an enemy rook or queen that is in a straight path to
    ## our king, unobstructed

    ## My idea is to scan outwards toward the nearest piece on the left or right  (and up&down)
    ## If that piece is a rook or queen we are in check

    for k, v in InternalBoard.items(): # InternalBoard = {"A1" : ["LIGHT", "PAWN"], ...}
        if v == ["DARK", "KING"]:
            AIKingPos = k


    KingFile = AIKingPos[0]
    KingRank = int(AIKingPos[1])


    def CheckLeftRightRookQueen(L, R_, step):
        for i in range(L, R_, step):
            if InternalBoard.get(chr(i) + str(KingRank)) != None: ## if there is a piece
                if (InternalBoard.get(chr(i) + str(KingRank))[0] == "LIGHT"):
                    if (InternalBoard.get(chr(i) + str(KingRank))[1] == "QUEEN"):
                        return [True, "QUEEN"]
                    elif (InternalBoard.get(chr(i) + str(KingRank))[1] == "ROOK"):
                        return [True, "ROOK"]
                    else:
                        return [False, 0]
                else:
                    return [False, 0];

        return [False, 0]

    ## Go left from the King's pos
    Temp = (CheckLeftRightRookQueen(ord(KingFile)-1, ord("A")-1, -1))
    if Temp[0]: return Temp

    ## Go right from the King's pos
    Temp = (CheckLeftRightRookQueen(ord(KingFile)+1, ord("H")+1, 1))
    if Temp[0]: return Temp

    def CheckTopBotRookQueen(L, R_, step):
        for i in range(L, R_, step):
            if InternalBoard.get(KingFile + str(i)) != None:
                if (InternalBoard.get(KingFile + str(i) )[0] == "LIGHT"):
                    if (InternalBoard.get(KingFile + str(i))[1] == "QUEEN"):
                        return [True, "QUEEN"]
                    elif (InternalBoard.get(KingFile + str(i))[1] == "ROOK"):
                        return [True, "ROOK"]
                    else: ## If a White piece is the first to be hit by the algorithm but it is not a
                        ## queen or a rook then the AI is not in check
                        return [False, 0];
                else: ## If the first piece we hit outwards is a Black piece then we cannot be in check as it blocks
                    ## any and all pieces 'behind' it
                    return [False, 0];

        return [False, 0]

    ## Go to top
    Temp = (CheckTopBotRookQueen(KingRank+1, 8+1,1))
    if Temp[0]: return Temp

    ## Go to bot
    Temp = (CheckTopBotRookQueen(KingRank-1, 1-1, -1))
    if Temp[0]: return Temp

    def CheckDiagonalBishop(L, R_, step, RankDirection):
        if RankDirection == "Upwards":
            CurrentRank = KingRank+1;
            for i in range(L, R_, step):
                if InternalBoard.get(chr(i) + str(CurrentRank)) != None: ## if there is a piece
                    if (InternalBoard.get(chr(i) + str(CurrentRank))[0] == "LIGHT"):
                        if (InternalBoard.get(chr(i) + str(CurrentRank))[1] == "BISHOP"):
                            return [True, "BISHOP"]
                        elif (InternalBoard.get(chr(i) + str(CurrentRank))[1] == "QUEEN"):
                            return [True, "QUEEN"]
                        else:
                            return [False, 0]
                    else:
                        return [False, 0]
                CurrentRank += 1;

        elif RankDirection == "Downwards":
            CurrentRank = KingRank-1;
            for i in range(L, R_, step):
                if InternalBoard.get(chr(i) + str(CurrentRank)) != None: ## if there is a piece
                    if (InternalBoard.get(chr(i) + str(CurrentRank))[0] == "LIGHT"):
                        if (InternalBoard.get(chr(i) + str(CurrentRank))[1] == "BISHOP"):
                            return [True, "BISHOP"]
                        elif (InternalBoard.get(chr(i) + str(CurrentRank))[1] == "QUEEN"):
                            return [True, "QUEEN"]
                        else:
                            return [False, 0]
                    else:
                        return [False, 0];
                CurrentRank -= 1;

        return [False, 0]

    # Now we need to run this function 4 times

    # Towards the top Right
    Temp = (CheckDiagonalBishop(ord(KingFile)+1, ord("H")+1, 1, "Upwards"))
    if Temp[0]: return Temp;

    # Towards the bottom Right
    Temp = (CheckDiagonalBishop(ord(KingFile)+1, ord("H")+1, 1, "Downwards"))
    if Temp[0]: return Temp;

    # Towards the top left
    Temp = (CheckDiagonalBishop(ord(KingFile)-1, ord("A")-1, -1, "Upwards"))
    if Temp[0]: return Temp;

    # Towards the bottom left
    Temp = (CheckDiagonalBishop(ord(KingFile)-1, ord("A")-1, -1, "Downwards"))
    if Temp[0]: return Temp;

    # We are done checking the Rook, Queen, and Bishop. The knights and pawns still remain.

    def InCheckByKnight():

        Modifiers = [
                        [-2,+1],[-1,+2],[+2,+1],[+1,+2],
                        [-2,-1],[-1,-2],[+2,-1],[+1,-2]
                    ]

        for Modifier in Modifiers:
            if InternalBoard.get(chr(ord(KingFile)+Modifier[0]) + str(KingRank+Modifier[1])) == ["LIGHT","KNIGHT"]:
                return True;

    if InCheckByKnight(): return [True, "KNIGHT"];

    def InCheckByPawn():
        # For the black king, there simply needs to be a pawn at the bottom-left or the bottom-right to be in check
        if InternalBoard.get(chr(ord(KingFile)-1)+str(KingRank-1))==["LIGHT","PAWN"]:
            return True;
        elif InternalBoard.get(chr(ord(KingFile)+1)+str(KingRank-1))==["LIGHT","PAWN"]:
            return True

    if InCheckByPawn(): return [True, "PAWN"];

    def InCheckByEnemyKing():
        '''KingFile, KingRank, AIKingPos'''
        EnemyKingPos = None
        for k, v in InternalBoard.items():
            if v == ["LIGHT", "KING"]:
                EnemyKingPos = k
        if EnemyKingPos != None:
            EnemyKingFile = EnemyKingPos[0]
            EnemyKingRank = int(EnemyKingPos[1])

            if abs(KingRank - EnemyKingRank) <= 1 and abs(ord(EnemyKingFile) - ord(KingFile)) <= 1:
                return True
        return False

    if InCheckByEnemyKing(): return [True, "KING"]


    return [False, 0]




def CheckValidCastle(Side): # for the AI side, not the player side

    global InternalBoard, TilesChanged

    if Side == "Kingside":
        if InternalBoard.get("H8") != ["DARK", "ROOK"]:
            return False # TilesChanged only track black pieces, not White captures

        if ("E8" not in TilesChanged) and ("H8" not in TilesChanged):
            if (InternalBoard.get("F8") is None ) and (InternalBoard.get("G8") is None):
                if not AIInCheck(InternalBoard)[0]:
                    # Now we need to check the squares the King passes through,
                    # Kingside => F8 && G8
                    FakeInternalBoard = InternalBoard.copy()

                    del FakeInternalBoard["E8"]

                    FakeInternalBoard["F8"] = ["DARK", "KING"]
                    if AIInCheck(FakeInternalBoard)[0]:
                        return False

                    del FakeInternalBoard["F8"]
                    FakeInternalBoard["G8"] = ["DARK", "KING"]

                    if AIInCheck(FakeInternalBoard)[0]:
                        return False

                    return True
    elif Side == "Queenside":
        if InternalBoard.get("A8") != ["DARK", "ROOK"]:
            return False # TilesChanged only track black pieces, not White captures
        if ("E8" not in TilesChanged) and ("A8" not in TilesChanged):
            if (InternalBoard.get("B8") == None ) and ( InternalBoard.get("C8") == None ) and ( InternalBoard.get("D8") == None ):
                if not AIInCheck(InternalBoard)[0]:

                    FakeInternalBoard = InternalBoard.copy()

                    del FakeInternalBoard["E8"]

                    FakeInternalBoard["D8"] = ["DARK", "KING"]
                    if AIInCheck(FakeInternalBoard)[0]:
                        return False

                    del FakeInternalBoard["D8"]
                    FakeInternalBoard["C8"] = ["DARK", "KING"]

                    if AIInCheck(FakeInternalBoard)[0]:
                        return False
                    return True

def CheckValidEnPassant(MoveObj):
    global TilesChanged, PrevTilesChanged, BoardSnapshot, InternalBoard;
    LightPawnNextToAI = False
    LightPawnPos = "Z"
    if MoveObj.getFromRank() == 4 and InternalBoard.get(MoveObj.getFrom()) == ["DARK", "PAWN"]:
        if InternalBoard.get(chr(ord(MoveObj.getFromFile()) - 1) + "4") == ["LIGHT", "PAWN"]:
            LightPawnNextToAI = True
            LightPawnPos = chr(ord(MoveObj.getFromFile()) - 1) + "4"
        elif InternalBoard.get(chr(ord(MoveObj.getFromFile()) + 1) + "4") == ["LIGHT", "PAWN"]:
            LightPawnNextToAI = True
            LightPawnPos = chr(ord(MoveObj.getFromFile()) + 1) + "4"

    if BoardSnapshot.get(LightPawnPos[0] + "2") == ["LIGHT", "PAWN"]: # White pawn was moved already before the last move
        if InternalBoard.get(LightPawnPos[0] + "4") == ["LIGHT", "PAWN"] and InternalBoard.get(LightPawnPos[0] + "2") != ["LIGHT", "PAWN"]:
            pass
        else:
            return False
    else:
        return False



    if ( LightPawnNextToAI ) and ( LightPawnPos is not None ):
        if ( MoveObj.getToFile() == LightPawnPos[0] ) and ( MoveObj.getToRank() == 3 ):
            # we need to also do a self-check simulation
            FakeInternalBoard = InternalBoard.copy()
            del FakeInternalBoard[MoveObj.getFrom()]
            del FakeInternalBoard[LightPawnPos]
            FakeInternalBoard[MoveObj.getTo()] = ["DARK", "PAWN"]
            if AIInCheck(FakeInternalBoard)[0]:
                return False
            return True

    return False



def CheckMoveLegality(MoveFrom=None, MoveTo=None, SpecialMove=None):

    global InternalBoard



    ## Chess has 4 Types of Moves -> "Normal" Moves where you move from A->B,
    ## For example MoveFrom = "B1", MoveTo = "B3",
    ## we also have Promotion, En Passant, and Castling.
    ## If SpecialMove remains None I will assume that its just a normal move, otherwise
    ## I will check if SpecialMove has something. SpecialMove will be a string.
    ## eg. "Castle_Kingside", "Castle_Queenside", "Promote_B2_C1_BISHOP", "EnPassant_E5_D6"


    if SpecialMove == None: # Type "1" -> "Normal"

        if InternalBoard.get(MoveFrom) is None:
            return False

        if InternalBoard.get(MoveTo) is not None and InternalBoard.get(MoveTo)[0] == "DARK":     ## If the AI is trying to capture its own (dark) pieces, immediately invalidate it
            return False ## This also removes code duplication to check if AI is capturing its own pieces in EVERY single validation function

        ## I am trying to make this function robust as the nature of AI, especially weaker AI
        ## is definitely less understanding about the game rules
        ## If the AI is trying to move the white (player's) pieces, immediately invalidate it.
        if InternalBoard.get(MoveFrom)[0] != "DARK":
            return False;

        if MoveFrom == MoveTo:
            return False

        MoveFromFile = MoveFrom[0]
        MoveFromRank = int(MoveFrom[1])
        MoveToFile = MoveTo[0]
        MoveToRank = int(MoveTo[1])

        MoveObj = Move(MoveFrom, MoveTo, MoveFromFile, MoveFromRank, MoveToFile, MoveToRank)

        MoveValid = False

        if InternalBoard.get(MoveFrom)[1] == "PAWN":
            if CheckPawnMove(MoveObj):
                # Promotion is already handled by a different function; if we dont return False
                # here there will be a bug where Moving a pawn from 2 to 1 w/o promotion would be valid.
                if MoveObj.getToRank() != 1:
                    MoveValid = True

        elif InternalBoard.get(MoveFrom)[1] == "KNIGHT":
            if CheckKnightMove(MoveObj):
                MoveValid = True

        elif InternalBoard.get(MoveFrom)[1] == "ROOK":
            if CheckRookMove(MoveObj):
                MoveValid = True

        elif InternalBoard.get(MoveFrom)[1] == "BISHOP":
            if CheckBishopMove(MoveObj):
                MoveValid = True

        elif InternalBoard.get(MoveFrom)[1] == "QUEEN":
            if CheckRookMove(MoveObj) or CheckBishopMove(MoveObj):
                MoveValid = True

        elif InternalBoard.get(MoveFrom)[1] == "KING":
            if CheckKingMove(MoveObj):
                MoveValid = True

        if MoveValid: # any valid move that puts the AI in check is Invalid
            InternalBoardCopy = InternalBoard.copy()
            InternalBoardCopy[MoveObj.getTo()] = InternalBoardCopy.get(MoveObj.getFrom())
            del InternalBoardCopy[MoveObj.getFrom()]

            if not AIInCheck(InternalBoardCopy)[0]:
                MoveValid = True
            else:
                MoveValid = False

        if not MoveValid:
            return False
        else:
            return True


    else:
        if SpecialMove.startswith("Castle"): ## Format : "Castle_Queenside" / "Castle_Kingside"
            Side = SpecialMove.split("_")[1] ## will return "Queenside" or "Kingside"
            if CheckValidCastle(Side):
                return True
        elif SpecialMove.startswith("Promote"):
            ## Format: eg. "Promote_B2_C1_KNIGHT"
            MoveFrom = SpecialMove.split("_")[1] ## Eg. "B2"
            MoveTo = SpecialMove.split("_")[2] ## Eg. C1
            PieceType = SpecialMove.split("_")[3] ## Eg. "QUEEN"

            MoveFromFile = MoveFrom[0]
            MoveFromRank = int(MoveFrom[1])
            MoveToFile = MoveTo[0]
            MoveToRank = int(MoveTo[1])

            MoveObj = Move(MoveFrom, MoveTo, MoveFromFile, MoveFromRank, MoveToFile, MoveToRank)

            if CheckValidPromotion(MoveObj, PieceType):
                return True
        elif SpecialMove.startswith("EnPassant"):
            ## Format: eg. "EnPassant_B2_C1"
            MoveFrom = SpecialMove.split("_")[1] ## Eg. "B2"
            MoveTo = SpecialMove.split("_")[2] ## Eg. C1

            MoveFromFile = MoveFrom[0]
            MoveFromRank = int(MoveFrom[1])
            MoveToFile = MoveTo[0]
            MoveToRank = int(MoveTo[1])

            MoveObj = Move(MoveFrom, MoveTo, MoveFromFile, MoveFromRank, MoveToFile, MoveToRank)

            if CheckValidEnPassant(MoveObj):
                return True

    return False


import random

def AllValidMoves(GameBoard):
    Moves = []
    if CheckMoveLegality(SpecialMove="Castle_Queenside"):
        Moves.append([None, None, "Castle_Queenside"])
    if CheckMoveLegality(SpecialMove="Castle_Kingside"):
        Moves.append([None, None, "Castle_Kingside"])
    for From, Piece in GameBoard.items():
        if Piece[0] != "DARK":
            continue
        for File in "ABCDEFGH":
            for Rank in "12345678":
                To = File + Rank
                if CheckMoveLegality(SpecialMove="EnPassant_" + From + "_" + To):
                    Moves.append([None, None, "EnPassant_" + From + "_" + To])
                for item in ["QUEEN", "ROOK", "BISHOP", "KNIGHT"]:
                    if CheckMoveLegality(SpecialMove="Promote_" + From + "_" + To + "_" + item):
                        Moves.append([None, None, "Promote_" + From + "_" + To + "_" + item])
                if CheckMoveLegality(From, To):
                    Moves.append([From, To, None])
    if not Moves:
        return list()
    return Moves


def AIMakeMove(GameBoard):



    AllMoves = AllValidMoves(GameBoard)
    if len(AllMoves) == 0:
        return None


    def GetNoWhitePiecesOfType(GameBoard, PIECE):
        ctr = 0
        for tile, value in GameBoard.items():
            if value == ["LIGHT", PIECE]:
                ctr += 1
        return ctr

    def CanBeCapturedBlack(GameBoard, Square): # function works for black pieces
        # im re-using the AI in check function for this
        FakeGameBoard = GameBoard.copy()
        AIKingPos = None

        for Piece in FakeGameBoard:
            if FakeGameBoard.get(Piece) == ["DARK", "KING"]:
                AIKingPos = Piece

        del FakeGameBoard[AIKingPos]

        FakeGameBoard[Square] = ["DARK", "KING"]

        if AIInCheck(FakeGameBoard)[0]:
            return AIInCheck(FakeGameBoard)

        return [False, 0]

    def CanBeCapturedWhite(GameBoard, Square): # function works for white pieces
        # bc the AIInCheck only works for black (AI), I have another approach ->
        # 1. Delete the black king
        # 2. replace all white pieces with black pieces and vice versa
        # 3. Replace the piece on the Sqaure with the black king,
        # 4. Run the AIInCheck function

        if Square is None: return [False, 0]

        FakeGameBoard = GameBoard.copy()
        AIKingPos = None

        for Piece in FakeGameBoard:
            if FakeGameBoard.get(Piece) == ["DARK", "KING"]:
                AIKingPos = Piece
        # step 1 ->
        del FakeGameBoard[AIKingPos]

        # step 2 ->
        for Piece in FakeGameBoard:
            PieceContents = FakeGameBoard.get(Piece)
            if PieceContents[0] == "DARK":
                FakeGameBoard[Piece] = ["LIGHT", PieceContents[1]]
            else:
                # if its light
                FakeGameBoard[Piece] = ["DARK", PieceContents[1]]

        # step 3 ->
        FakeGameBoard[Square] = ["DARK", "KING"]

        # step 4 ->
        if AIInCheck(FakeGameBoard)[0]:
            return AIInCheck(FakeGameBoard)

        return [False, 0]





    def ChooseMove(AllValidMovesList, GameBoard):
        global WhiteInCheckCounter
        '''GameBoard is a Dict, looks like {"B2" : ["LIGHT", "PAWN"]}
        AllValidMoves is a List of Lists , eg. [["A2", "A4", None]]
        None can be replaced with a valid En Passant, Castling, or Promotion string, then the 1st two will be None

        My approach vir En Passant, Castling en Promotion is feitlik, as jy dit kan doen, MOET jy dit doen.
        '''
        # return random.choice(AllValidMoves)

        PiecePoints = {"PAWN" : 10, "KNIGHT" : 30, "BISHOP" : 33, "ROOK" : 50, "QUEEN" : 90}

        for i in range(len(AllValidMovesList)):
            move = AllValidMovesList[i] # nou het ons index + move self
            move.append(0) # this is the score
            if not move[2]:
                GameBoardCopy = GameBoard.copy()
                FromPiece = GameBoardCopy.get(move[0])
                del GameBoardCopy[move[0]]
                GameBoardCopy[move[1]] = FromPiece

                FromTile = move[0] # -> "A1"
                Piece = GameBoardCopy.get(move[1])[1] # -> "PAWN"
                ToTile = move[1] # -> "C6"


                # Now its time to add all of the handcrafted AI heuristics

                # GameBoard is "Voor" die simulated move,
                # GameBoardCopy is "na" die simulated move

                # Die 3 variables is Piece ("PAWN"), geen kleur NB, FromTile, ToTile

                # Heuristic no 1. Material Gain / Captures points

                # Free Capture

                CaptureMove = False

                if GetNoWhitePiecesOfType(GameBoard, "PAWN") - 1 == GetNoWhitePiecesOfType(GameBoardCopy, "PAWN"):
                    AllValidMovesList[i][-1] += PiecePoints["PAWN"] # score changed to 10
                    CaptureMove = True

                if GetNoWhitePiecesOfType(GameBoard, "KNIGHT") - 1 == GetNoWhitePiecesOfType(GameBoardCopy, "KNIGHT"):
                    AllValidMovesList[i][-1] += PiecePoints["KNIGHT"] # score changed to 30
                    CaptureMove = True

                if GetNoWhitePiecesOfType(GameBoard, "BISHOP") - 1 == GetNoWhitePiecesOfType(GameBoardCopy, "BISHOP"):
                    AllValidMovesList[i][-1] += PiecePoints["BISHOP"] # score changed to 33
                    CaptureMove = True

                if GetNoWhitePiecesOfType(GameBoard, "ROOK") - 1 == GetNoWhitePiecesOfType(GameBoardCopy, "ROOK"):
                    AllValidMovesList[i][-1] += PiecePoints["ROOK"] # score changed to 50
                    CaptureMove = True

                if GetNoWhitePiecesOfType(GameBoard, "QUEEN") - 1 == GetNoWhitePiecesOfType(GameBoardCopy, "QUEEN"):
                    AllValidMovesList[i][-1] += PiecePoints["QUEEN"] # score changed to 90
                    CaptureMove = True

                # Trade

                if CanBeCapturedBlack(GameBoardCopy, ToTile)[0]:
                    # Good / Bad / equal trade
                    AllValidMovesList[i][-1] -= PiecePoints.get(Piece);

                # Heuristic no 2 -> Center Control

                def CenterPointsRank(FileRank):
                    Rank = int( FileRank[1] )
                    return 4 - math.floor(abs(Rank - 4.5))

                def CenterPointsFile(FileRank):
                    File = FileRank[0].upper()
                    # A = 1, H = 8
                    # ord("A") == 65, thus 65 - 64 == 1
                    return 4 - math.floor(abs(ord(File) - 64 - 4.5))

                def CenterPoints(FileRank):
                    AddedPoints = CenterPointsRank(FileRank) + CenterPointsFile(FileRank)
                    return (AddedPoints // 2) - 2 # penalise moving away from center

                if Piece != "KING":
                    AllValidMovesList[i][-1] += CenterPoints(ToTile)

                # no. 3 -> Piece Development (Knight + Bishop)
                # This just incentivises the AI even more to develop the Knights and
                # Bishops (a.k.a get them off of the back rank)

                if (Piece in ["KNIGHT", "BISHOP"]) and (FromTile[1] == "8"):
                    AllValidMovesList[i][-1] += 3;

                # no. 4 -> Reward Checkmate massively and deter Stalemate massively

                WhiteKingPos = None

                for Tile, TileContents in GameBoardCopy.items():
                    if TileContents == ["LIGHT", "KING"]:
                        WhiteKingPos = Tile

                GameBoardCopyInverted = dict()

                for Tile in GameBoardCopy:
                    PieceContents = GameBoardCopy.get(Tile)
                    NewRank = str(9 - int(Tile[1]))
                    if PieceContents[0] == "DARK":
                        GameBoardCopyInverted[Tile[0] + NewRank] = ["LIGHT", PieceContents[1]]
                    else:
                        # if its light
                        GameBoardCopyInverted[Tile[0] + NewRank] = ["DARK", PieceContents[1]]

                WhiteInCheckMate = False
                WhiteInCheck = False
                WhiteInStaleMate = False

                if WhiteKingPos is not None and CanBeCapturedWhite(GameBoardCopy, WhiteKingPos)[0]:
                    if CanBeCapturedWhite(GameBoardCopy, WhiteKingPos)[0]:
                        WhiteInCheck = True
                        AllValidMovesList[i][-1] += 2;
                        if not AllValidMoves(GameBoardCopyInverted):
                            WhiteInCheckMate = True
                            AllValidMovesList[i][-1] += 10000;
                    else:
                        if not AllValidMoves(GameBoardCopyInverted):
                            WhiteInStaleMate = True
                            AllValidMovesList[i][-1] -= 10000;


                # Deter repeated checking
                if WhiteInCheck and not WhiteInCheckMate:
                    WhiteInCheckCounter += 1

                AllValidMovesList[i][-1] -= WhiteInCheckCounter * 40;


                # no. 5 -> Global Hanging-Piece Check
                # Check every piece if it can be captured, if it was
                # ok (not capturable) beforehand but not after the simulated move, "Flag" it
                Max_Capturable = 0

                for Tile in GameBoardCopy:
                    if GameBoardCopy.get(Tile)[0] == "DARK":
                        if CanBeCapturedBlack(GameBoardCopy, Tile)[0] and Tile != ToTile:
                            Max_Capturable = max(Max_Capturable, PiecePoints.get ( GameBoardCopy.get(Tile)[1] ) )


                AllValidMovesList[i][-1] -= Max_Capturable

            else:
                # Special Move

                SpecialMove = move[2]
                print(SpecialMove)

                if SpecialMove.startswith("Promote"):

                    GameBoardAfterPromo = GameBoard.copy()
                    FromTile = SpecialMove.split("_")[1]
                    ToTile = SpecialMove.split("_")[2]
                    PromotionPieceType = SpecialMove.split("_")[3] ## Eg. "QUEEN"



                    del GameBoardAfterPromo[FromTile]
                    GameBoardAfterPromo[ToTile] = ["DARK", PromotionPieceType]

                    if GameBoard.get(ToTile) is not None:
                        AllValidMovesList[i][-1] += PiecePoints.get(GameBoard.get(ToTile))

                    if CanBeCapturedBlack(GameBoardAfterPromo, ToTile)[0]:
                         AllValidMovesList[i][-1] -= 100; # not a good move


                    AllValidMovesList[i][-1] -= PiecePoints.get("PAWN")
                    AllValidMovesList[i][-1] += PiecePoints.get(PromotionPieceType)


                elif SpecialMove.startswith("Castle"):
                    GameBoardAfterCastle = GameBoard.copy()
                    Side = SpecialMove.split("_")[1]

                    if Side == "Kingside":
                        del GameBoardAfterCastle["E8"]
                        del GameBoardAfterCastle["H8"]
                        GameBoardAfterCastle["G8"] = ["DARK", "KING"]
                        GameBoardAfterCastle["F8"] = ["DARK", "ROOK"]
                        AllValidMovesList[i][-1] += 15  # Slight preference for kingside safety
                    else:  # Queenside
                        del GameBoardAfterCastle["E8"]
                        del GameBoardAfterCastle["A8"]
                        GameBoardAfterCastle["C8"] = ["DARK", "KING"]
                        GameBoardAfterCastle["D8"] = ["DARK", "ROOK"]
                        AllValidMovesList[i][-1] += 12

                    # Global Hanging-Piece Check (in case castling left something else hanging)
                    Max_Capturable = 0
                    for Tile, Contents in GameBoardAfterCastle.items():
                        if Contents[0] == "DARK" and Contents[1] != "KING":
                            if CanBeCapturedBlack(GameBoardAfterCastle, Tile)[0]:
                                Max_Capturable = max(Max_Capturable, PiecePoints.get(Contents[1], 0))
                    AllValidMovesList[i][-1] -= Max_Capturable

                    # Check if the newly placed Rook gives Check!
                    WhiteKingPos = None
                    for Tile, Contents in GameBoardAfterCastle.items():
                        if Contents == ["LIGHT", "KING"]:
                            WhiteKingPos = Tile

                    if WhiteKingPos is not None and CanBeCapturedWhite(GameBoardAfterCastle, WhiteKingPos)[0]:
                        AllValidMovesList[i][-1] += 2

                else: # en passant
                    MoveFrom = SpecialMove.split("_")[1] ## Eg. "B2"
                    MoveTo = SpecialMove.split("_")[2] ## Eg. C1

                    GameBoardAfterEnPassant = GameBoard.copy()
                    del GameBoardAfterEnPassant[MoveFrom]
                    del GameBoardAfterEnPassant[MoveTo[0] + "4"]
                    GameBoardAfterEnPassant[MoveTo] = ["DARK", "PAWN"]

                    AllValidMovesList[i][-1] += PiecePoints.get("PAWN")

                    if CanBeCapturedBlack(GameBoardAfterEnPassant, MoveTo)[0]:
                        AllValidMovesList[i][-1] -= PiecePoints.get("PAWN")


        MinNoTimesToAdd = 999

        for Move in AllValidMovesList:
            MinNoTimesToAdd = min(Move[-1], MinNoTimesToAdd)

        print(MinNoTimesToAdd)

        for Move in AllValidMovesList:
            NewScore = Move[-1] * 10000 + abs(MinNoTimesToAdd)
            Move[-1] = NewScore
        try:
            max_score = -100000
            max_i = 0


            for i in range(0, len(AllValidMovesList)):
                max_score = max(max_score, AllValidMovesList[i][-1])
                if max_score == AllValidMovesList[i][-1]:
                    max_i = i
            return AllValidMovesList[max_i]



        except Exception as e:
            print(e)
            return AllValidMovesList[0]


    return ChooseMove(AllMoves, GameBoard)





def ReceiveBoard(GameBoard): ## Bv. {"A1" : ["LIGHT", "PAWN"], ...}
    global InternalBoard, TilesChanged, PrevTilesChanged;
    InternalBoard = GameBoard;
    PrevTilesChanged = TilesChanged.copy()


def ReceiveBoardOut():
    global InternalBoard, PrevTilesChanged, TilesChanged, BoardSnapshot;

    import traceback

    try:
        MoveFrom, MoveTo, SpecialMove, _ = AIMakeMove(InternalBoard)
    except TypeError:
        traceback.print_exc()
        return None


    if not SpecialMove:
        Piece = InternalBoard.get(MoveFrom)[1]
        del InternalBoard[MoveFrom]
        InternalBoard[MoveTo] = ["DARK", Piece]
        PrevTilesChanged = TilesChanged.copy();
        TilesChanged.add(MoveFrom)
        TilesChanged.add(MoveTo)
    else:
        if SpecialMove.startswith("Promote"):
            MoveFrom = SpecialMove.split("_")[1] ## Eg. "B2"
            MoveTo = SpecialMove.split("_")[2] ## Eg. C1
            PieceType = SpecialMove.split("_")[3] ## Eg. "QUEEN"

            del InternalBoard[MoveFrom]
            InternalBoard[MoveTo] = ["DARK", PieceType]
            PrevTilesChanged = TilesChanged.copy()
            TilesChanged.add(MoveFrom)
            TilesChanged.add(MoveTo)

        if SpecialMove.startswith("Castle"):
            Side = SpecialMove.split("_")[1] ## will return "Queenside" or "Kingside"
            if Side == "Kingside":
                del InternalBoard["E8"]
                del InternalBoard["H8"]

                InternalBoard["G8"] = ["DARK", "KING"]
                InternalBoard["F8"] = ["DARK", "ROOK"]

                PrevTilesChanged = TilesChanged.copy()

                TilesChanged.add("E8")
                TilesChanged.add("H8")

                TilesChanged.add("G8")
                TilesChanged.add("F8")
            else:
                '''Queenside'''
                del InternalBoard["E8"]
                del InternalBoard["A8"]

                InternalBoard["C8"] = ["DARK", "KING"]
                InternalBoard["D8"] = ["DARK", "ROOK"]

                PrevTilesChanged = TilesChanged.copy()

                TilesChanged.add("E8")
                TilesChanged.add("A8")

                TilesChanged.add("C8")
                TilesChanged.add("D8")

        if SpecialMove.startswith("EnPassant"):
            MoveFrom = SpecialMove.split("_")[1] ## Eg. "B2"
            MoveTo = SpecialMove.split("_")[2] ## Eg. C1

            # We need only the "MoveToFile"
            MoveToFile = MoveTo[0]

            InternalBoard[MoveTo] = InternalBoard[MoveFrom]
            del InternalBoard[MoveFrom]

            del InternalBoard[MoveToFile + "4"] # It will always be the 4th rank

            # 3 Tiles have changed, MoveFrom, MoveTo, and "MoveToFile + "4""

            PrevTilesChanged = TilesChanged.copy()

            TilesChanged.add(MoveFrom)
            TilesChanged.add(MoveTo)
            TilesChanged.add(MoveToFile + "4")






    BoardSnapshot = InternalBoard.copy()
    return InternalBoard



