"""Exact shortest-path solver for make.fun '64-Maze Blitz'.

Reads the batch of mazes from the single file in /input and writes one
answer per maze to /output/<id>.out: the minimum 4-directional steps
from 'S' to 'E', or -1 when unreachable.

Bitset breadth-first search with a flat-BFS fallback. Each maze becomes
one big integer bitboard (wall-padded rows), so expanding a whole BFS
layer is four big-integer shifts and a mask, all in C, instead of a
Python loop over every cell. Rows are turned into bits by a bytes
translation ('#' -> '1', everything else -> '0') plus int(..., 2), no
per-cell parsing. A long thin corridor defeats the bitset (one layer
per step, thousands of layers), so when the frontier stays tiny after
16 layers the search switches to flat BFS seeded from the bitset
frontier, which walks a corridor cell by cell far faster.
"""
import os

_TABLE = bytes(49 if i == 35 else 48 for i in range(256))  # '#' -> '1', else '0'


def _flat_finish(rows_list, rows, cols, stride, walls, visited, frontier, dist, target):
    """Continue BFS on a flat padded grid from a bitset frontier."""
    pad = b"#" * stride
    seen = bytearray(pad + b"#" + b"##".join(rows_list) + b"#" + pad)

    def flat_pos(p):
        q, rem = divmod(p, stride)
        return (rows - q + 1) * stride + (cols - rem + 1)

    reached = visited & ~walls
    while reached:
        lsb = reached & -reached
        seen[flat_pos(lsb.bit_length() - 1)] = 35
        reached -= lsb
    queue = []
    bits = frontier
    while bits:
        lsb = bits & -bits
        queue.append(flat_pos(lsb.bit_length() - 1))
        bits -= lsb
    target_pos = flat_pos(target)
    append = queue.append
    head = 0
    level_end = len(queue)
    while head < len(queue):
        if head == level_end:
            dist += 1
            level_end = len(queue)
        pos = queue[head]
        head += 1
        nb = pos - 1
        if seen[nb] != 35:
            if nb == target_pos:
                return dist + 1
            seen[nb] = 35
            append(nb)
        nb = pos + 1
        if seen[nb] != 35:
            if nb == target_pos:
                return dist + 1
            seen[nb] = 35
            append(nb)
        nb = pos - stride
        if seen[nb] != 35:
            if nb == target_pos:
                return dist + 1
            seen[nb] = 35
            append(nb)
        nb = pos + stride
        if seen[nb] != 35:
            if nb == target_pos:
                return dist + 1
            seen[nb] = 35
            append(nb)
    return -1


def solve(data):
    tokens = data.split()
    if not tokens:
        return ""
    t = int(tokens[0])
    idx = 1
    answers = []
    table = _TABLE
    for _ in range(t):
        rows = int(tokens[idx])
        cols = int(tokens[idx + 1])
        idx += 2
        stride = cols + 2
        rows_list = tokens[idx:idx + rows]
        idx += rows
        chunk = b"".join(rows_list)
        sr, sc = divmod(chunk.find(b"S"), cols)
        er, ec = divmod(chunk.find(b"E"), cols)
        start = (rows - sr) * stride + (cols - sc)
        target = (rows - er) * stride + (cols - ec)
        pad = b"1" * stride
        fields = [b"1" + row.translate(table) + b"1" for row in rows_list]
        walls = int(pad + b"".join(fields) + pad, 2)
        target_bit = 1 << target
        frontier = 1 << start
        visited = walls | frontier
        dist = 0
        answer = -1
        while frontier:
            frontier = (
                (frontier << 1)
                | (frontier >> 1)
                | (frontier << stride)
                | (frontier >> stride)
            ) & ~visited
            dist += 1
            if frontier & target_bit:
                answer = dist
                break
            visited |= frontier
            if dist == 16 and frontier.bit_count() <= 2:
                answer = _flat_finish(
                    rows_list, rows, cols, stride, walls, visited, frontier, dist, target
                )
                break
        answers.append(str(answer))
    return "\n".join(answers) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write(solve(data))


if __name__ == "__main__":
    main()
