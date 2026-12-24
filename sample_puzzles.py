# Each word is one row; 0 is an empty cell.
_PUZZLES = (
    """530070000 600195000 098000060 800060003 400803001
       700020006 060000280 000419005 000080079""",
    """003020600 900305001 001806400 008102900 700000008
       006708200 002609500 800203009 005010300""",
    """504070910 072100040 000040067 800700000 000853001
       010900050 060500200 080410605 300000179""",
)

SAMPLE_PUZZLES = [[[int(digit) for digit in row] for row in puzzle.split()]
                  for puzzle in _PUZZLES]


def get_sample_puzzle(index=0):
    return [row[:] for row in SAMPLE_PUZZLES[index]]