"""64-Maze Blitz solver: shortest S->E path per maze, -1 if unreachable.

Strategy
--------
A maze is packed into one big integer.  Every row gets a wall cell on
both sides and the whole board gets a wall row top and bottom, so the
four neighbours of any cell are the bit positions +/-1 and +/-stride.
Expanding a BFS frontier is then four shifts of a big int plus a mask
against the cells already seen: the heavy lifting happens in C.

Rows become bits through a bytes translation table ('#' -> '1', every
other byte -> '0') followed by int(..., 2); no cell is parsed in
Python.  Start and target are located with bytes.find on the joined
rows.

One shape defeats the bitset: a long thin corridor, where each BFS
layer advances a single step and thousands of layers are needed.  When
the frontier is still tiny after a few layers the search hands over to
a plain flat-grid BFS seeded with the cells the bitset already reached,
which walks a corridor cell by cell much faster.
"""

import os

# Translation table: '#' (35) maps to '1' (49), all other bytes to '0'.
_BIT_OF = bytes(49 if value == 35 else 48 for value in range(256))

# Hand over to flat BFS when the frontier is this small after this many
# bitset layers: the signature of a corridor.
_CORRIDOR_LAYER = 16
_CORRIDOR_WIDTH = 2


class Board:
    """One maze packed as a bitboard plus the geometry to read it."""

    __slots__ = ("rows", "cols", "stride", "lines", "walls", "start", "goal")

    def __init__(self, lines, rows, cols):
        self.lines = lines
        self.rows = rows
        self.cols = cols
        self.stride = cols + 2
        joined = b"".join(lines)
        self.start = self._bit_index(joined.find(b"S"))
        self.goal = self._bit_index(joined.find(b"E"))
        self.walls = self._pack_walls()

    def _bit_index(self, flat_offset):
        """Map an offset in the joined rows to a bit position.

        Bit 0 is the bottom-right padded cell, so both coordinates are
        mirrored: row r counts from the top in the input but from the
        bottom in the integer, likewise for the column.
        """
        row, col = divmod(flat_offset, self.cols)
        return (self.rows - row) * self.stride + (self.cols - col)

    def _pack_walls(self):
        pad_row = b"1" * self.stride
        body = b"".join(
            b"1" + line.translate(_BIT_OF) + b"1" for line in self.lines
        )
        return int(pad_row + body + pad_row, 2)


def _expand(frontier, stride, blocked):
    """All unblocked neighbours of a frontier, as one bitset."""
    spread = (
        (frontier << 1)
        | (frontier >> 1)
        | (frontier << stride)
        | (frontier >> stride)
    )
    return spread & ~blocked


def _bits_of(mask):
    """Yield the positions of the set bits in a mask."""
    while mask:
        lowest = mask & -mask
        yield lowest.bit_length() - 1
        mask -= lowest


def _corridor_finish(board, blocked, frontier, distance):
    """Finish the search on a flat padded grid.

    ``blocked`` holds walls plus every cell the bitset phase reached;
    ``frontier`` is its last layer, at ``distance`` steps from S.
    Returns the remaining distance to E plus ``distance``, or -1.
    """
    stride = board.stride
    pad = b"#" * stride
    grid = bytearray(pad + b"#" + b"##".join(board.lines) + b"#" + pad)

    def flat_index(bit_pos):
        # Mirror both axes back: bit coordinates run bottom-right up,
        # grid coordinates run top-left down.
        q, rem = divmod(bit_pos, stride)
        return (board.rows - q + 1) * stride + (board.cols - rem + 1)

    for pos in _bits_of(blocked & ~board.walls):
        grid[flat_index(pos)] = 35  # mark reached cells as walls
    queue = [flat_index(pos) for pos in _bits_of(frontier)]
    goal = flat_index(board.goal)

    # Neighbour checks are unrolled rather than looped over a tuple:
    # a corridor walks tens of thousands of cells through here, and the
    # tuple allocation per cell measurably slows the snake shape.
    push = queue.append
    head = 0
    layer_end = len(queue)
    while head < len(queue):
        if head == layer_end:
            distance += 1
            layer_end = len(queue)
        cell = queue[head]
        head += 1

        nxt = cell - stride
        if grid[nxt] != 35:
            if nxt == goal:
                return distance + 1
            grid[nxt] = 35
            push(nxt)
        nxt = cell + stride
        if grid[nxt] != 35:
            if nxt == goal:
                return distance + 1
            grid[nxt] = 35
            push(nxt)
        nxt = cell - 1
        if grid[nxt] != 35:
            if nxt == goal:
                return distance + 1
            grid[nxt] = 35
            push(nxt)
        nxt = cell + 1
        if grid[nxt] != 35:
            if nxt == goal:
                return distance + 1
            grid[nxt] = 35
            push(nxt)
    return -1


def _shortest(board):
    """BFS distance from S to E on one board, or -1."""
    goal_bit = 1 << board.goal
    frontier = 1 << board.start
    blocked = board.walls | frontier
    stride = board.stride
    distance = 0
    while frontier:
        frontier = _expand(frontier, stride, blocked)
        distance += 1
        if frontier & goal_bit:
            return distance
        blocked |= frontier
        if (
            distance == _CORRIDOR_LAYER
            and frontier.bit_count() <= _CORRIDOR_WIDTH
        ):
            return _corridor_finish(board, blocked, frontier, distance)
    return -1


def _boards(data):
    """Split the input batch into Board objects."""
    tokens = data.split()
    if not tokens:
        return
    count = int(tokens[0])
    cursor = 1
    for _ in range(count):
        rows = int(tokens[cursor])
        cols = int(tokens[cursor + 1])
        cursor += 2
        lines = tokens[cursor:cursor + rows]
        cursor += rows
        yield Board(lines, rows, cols)


def solve(data):
    """Answer every maze in the batch, one distance per line."""
    answers = [str(_shortest(board)) for board in _boards(data)]
    return "\n".join(answers) + "\n" if answers else ""


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as handle:
        payload = handle.read()
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(out_dir, stem + ".out"), "w") as handle:
        handle.write(solve(payload))


if __name__ == "__main__":
    main()
